"""Tests for CPU breakdown, per-package telemetry, internal boot, and PCI/USB inventory (#365)."""

from __future__ import annotations

import json
import logging
from typing import Any
from unittest.mock import AsyncMock, MagicMock

import pytest
from homeassistant.components.binary_sensor import BinarySensorDeviceClass
from homeassistant.const import STATE_OFF, STATE_ON, STATE_UNAVAILABLE, EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from custom_components.unraid_management_agent.api.events import (
    SystemUpdateEvent,
    parse_event,
)
from custom_components.unraid_management_agent.api.exceptions import (
    UnraidNotFoundError,
)
from custom_components.unraid_management_agent.api.models import (
    CPUBreakdown,
    CPUPackageInfo,
    PCIDeviceList,
    SystemBootInfo,
    SystemInfo,
    USBDevice,
    USBDeviceList,
)
from custom_components.unraid_management_agent.diagnostics import (
    async_get_config_entry_diagnostics,
)
from tests.producer_contract import fixture


def _system_with_cpu_telemetry() -> SystemInfo:
    """Return a SystemInfo parsed from the upstream cpu-telemetry fixture."""
    payload = json.loads(fixture("system-cpu-telemetry"))
    payload["hostname"] = "unraid-test"
    return SystemInfo.model_validate(payload)


def test_system_info_decodes_cpu_breakdown_and_packages_via_rest_and_ws() -> None:
    """SystemInfo decodes typed cpu_breakdown and cpu_packages on REST and WS."""
    raw = json.loads(fixture("system-cpu-telemetry"))
    info = SystemInfo.model_validate(raw)

    assert isinstance(info.cpu_breakdown, CPUBreakdown)
    assert info.cpu_breakdown.user == 25.4
    assert info.cpu_breakdown.iowait == 2.3
    assert info.cpu_breakdown.steal == 0.2
    assert info.cpu_breakdown.guest == 0.0

    assert info.cpu_packages is not None
    assert len(info.cpu_packages) == 2
    assert isinstance(info.cpu_packages[0], CPUPackageInfo)
    assert info.cpu_packages[0].id == 0
    assert info.cpu_packages[0].name == "package-0"
    assert info.cpu_packages[0].power_watts == 42.5
    assert info.cpu_packages[0].temp_celsius == 48.0
    assert info.cpu_packages[1].id == 1
    assert info.cpu_packages[1].power_watts == 38.2
    assert info.cpu_packages[1].temp_celsius == 46.5

    event = parse_event(
        {
            "event": "system_update",
            "timestamp": "2026-01-01T00:00:00Z",
            "data": raw,
        }
    )
    assert isinstance(event, SystemUpdateEvent)
    assert isinstance(event.data.cpu_breakdown, CPUBreakdown)
    assert event.data.cpu_breakdown.iowait == 2.3
    assert event.data.cpu_packages is not None
    assert len(event.data.cpu_packages) == 2

    # Legacy payloads omitting both fields still decode cleanly.
    legacy = SystemInfo.model_validate(
        {"hostname": "legacy", "cpu_usage_percent": 12.0}
    )
    assert legacy.cpu_breakdown is None
    assert legacy.cpu_packages is None


@pytest.mark.usefixtures(
    "mock_unraid_client_class",
    "mock_unraid_websocket_client_class",
)
async def test_cpu_breakdown_attributes_and_disabled_diagnostic_sensors(
    hass: HomeAssistant,
    mock_config_entry: Any,
    mock_async_unraid_client: MagicMock,
) -> None:
    """CPU usage exposes breakdown attributes; iowait and steal are disabled diagnostics."""
    mock_async_unraid_client.get_system_info = AsyncMock(
        return_value=_system_with_cpu_telemetry()
    )

    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    # Existing CPU usage entity ID and unique ID stay untouched and gain breakdown attrs.
    entity_reg = er.async_get(hass)
    cpu_entry = entity_reg.async_get("sensor.unraid_test_cpu_usage")
    assert cpu_entry is not None
    assert cpu_entry.unique_id == f"{mock_config_entry.entry_id}_cpu_usage"

    cpu_state = hass.states.get("sensor.unraid_test_cpu_usage")
    assert cpu_state is not None
    assert cpu_state.attributes["cpu_user_percent"] == 25.4
    assert cpu_state.attributes["cpu_nice_percent"] == 0.2
    assert cpu_state.attributes["cpu_system_percent"] == 8.1
    assert cpu_state.attributes["cpu_idle_percent"] == 62.5
    assert cpu_state.attributes["cpu_iowait_percent"] == 2.3
    assert cpu_state.attributes["cpu_irq_percent"] == 0.1
    assert cpu_state.attributes["cpu_softirq_percent"] == 1.2
    assert cpu_state.attributes["cpu_steal_percent"] == 0.2
    assert cpu_state.attributes["cpu_guest_percent"] == 0.0

    # cpu_iowait and cpu_steal are diagnostic sensors disabled by default.
    for key in ("cpu_iowait", "cpu_steal"):
        unique_id = f"{mock_config_entry.entry_id}_{key}"
        entity_id = entity_reg.async_get_entity_id(
            "sensor", "unraid_management_agent", unique_id
        )
        assert entity_id is not None
        reg_entry = entity_reg.async_get(entity_id)
        assert reg_entry is not None
        assert reg_entry.disabled_by is er.RegistryEntryDisabler.INTEGRATION
        assert reg_entry.entity_category is EntityCategory.DIAGNOSTIC
        assert hass.states.get(entity_id) is None

        # Enabling the entity surfaces the live value after reload.
        entity_reg.async_update_entity(entity_id, disabled_by=None)

    await hass.config_entries.async_reload(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    iowait_state = hass.states.get("sensor.unraid_test_cpu_iowait")
    steal_state = hass.states.get("sensor.unraid_test_cpu_steal")
    assert iowait_state is not None
    assert iowait_state.state == "2.3"
    assert steal_state is not None
    assert steal_state.state == "0.2"


@pytest.mark.usefixtures(
    "mock_unraid_client_class",
    "mock_unraid_websocket_client_class",
)
async def test_multi_socket_cpu_package_sensors_disabled_by_default(
    hass: HomeAssistant,
    mock_config_entry: Any,
    mock_async_unraid_client: MagicMock,
) -> None:
    """Multi-socket hosts create disabled diagnostic per-package power and temp sensors."""
    mock_async_unraid_client.get_system_info = AsyncMock(
        return_value=_system_with_cpu_telemetry()
    )

    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    entity_reg = er.async_get(hass)

    # Existing aggregate single-CPU power & temperature entities remain untouched.
    assert (
        entity_reg.async_get_entity_id(
            "sensor",
            "unraid_management_agent",
            f"{mock_config_entry.entry_id}_cpu_power",
        )
        == "sensor.unraid_test_cpu_power"
    )
    assert (
        entity_reg.async_get_entity_id(
            "sensor",
            "unraid_management_agent",
            f"{mock_config_entry.entry_id}_cpu_temperature",
        )
        == "sensor.unraid_test_cpu_temperature"
    )

    expected_packages = {
        "cpu_package_0_power": ("42.5", "package-0"),
        "cpu_package_0_temperature": ("48.0", "package-0"),
        "cpu_package_1_power": ("38.2", "package-1"),
        "cpu_package_1_temperature": ("46.5", "package-1"),
    }
    entity_ids: dict[str, str] = {}
    for key in expected_packages:
        unique_id = f"{mock_config_entry.entry_id}_{key}"
        entity_id = entity_reg.async_get_entity_id(
            "sensor", "unraid_management_agent", unique_id
        )
        assert entity_id is not None, f"Missing entity for {key}"
        reg_entry = entity_reg.async_get(entity_id)
        assert reg_entry is not None
        assert reg_entry.disabled_by is er.RegistryEntryDisabler.INTEGRATION
        assert reg_entry.entity_category is EntityCategory.DIAGNOSTIC
        assert hass.states.get(entity_id) is None
        entity_ids[key] = entity_id
        entity_reg.async_update_entity(entity_id, disabled_by=None)

    await hass.config_entries.async_reload(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    for key, (expected_state, expected_name) in expected_packages.items():
        state = hass.states.get(entity_ids[key])
        assert state is not None
        assert state.state == expected_state
        assert state.attributes["package_name"] == expected_name

    # When a package disappears from system telemetry, its sensors go unavailable.
    coordinator = mock_config_entry.runtime_data.coordinator
    coordinator.data.system = coordinator.data.system.model_copy(
        update={"cpu_packages": [coordinator.data.system.cpu_packages[0]]}
    )
    coordinator.async_update_listeners()
    await hass.async_block_till_done()

    assert hass.states.get(entity_ids["cpu_package_0_power"]).state == "42.5"
    assert hass.states.get(entity_ids["cpu_package_1_power"]).state == STATE_UNAVAILABLE
    assert (
        hass.states.get(entity_ids["cpu_package_1_temperature"]).state
        == STATE_UNAVAILABLE
    )


@pytest.mark.usefixtures(
    "mock_unraid_client_class",
    "mock_unraid_websocket_client_class",
)
async def test_single_socket_host_creates_no_cpu_package_sensors(
    hass: HomeAssistant,
    mock_config_entry: Any,
    mock_async_unraid_client: MagicMock,
) -> None:
    """Single-socket hosts (<=1 cpu_packages) do not create per-package sensors."""
    single_socket = _system_with_cpu_telemetry().model_copy(
        update={
            "cpu_packages": [
                CPUPackageInfo(
                    id=0, name="package-0", power_watts=42.5, temp_celsius=48.0
                )
            ]
        }
    )
    mock_async_unraid_client.get_system_info = AsyncMock(return_value=single_socket)

    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    entity_reg = er.async_get(hass)
    package_entities = [
        entry
        for entry in er.async_entries_for_config_entry(
            entity_reg, mock_config_entry.entry_id
        )
        if "_cpu_package_" in entry.unique_id
    ]
    assert package_entities == []


@pytest.mark.usefixtures(
    "mock_unraid_client_class",
    "mock_unraid_websocket_client_class",
)
async def test_system_boot_eligible_creates_boot_device_and_problem_binary_sensor(
    hass: HomeAssistant,
    mock_config_entry: Any,
    mock_async_unraid_client: MagicMock,
) -> None:
    """Unraid 7.3+ /system/boot exposes boot_device sensor and flash-internal problem."""
    boot_info = SystemBootInfo.model_validate(
        json.loads(fixture("system-boot-eligible"))
    )
    mock_async_unraid_client.get_system_boot = AsyncMock(return_value=boot_info)

    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    entity_reg = er.async_get(hass)

    boot_sensor_entry = entity_reg.async_get("sensor.unraid_test_boot_device")
    assert boot_sensor_entry is not None
    assert boot_sensor_entry.unique_id == f"{mock_config_entry.entry_id}_boot_device"
    assert boot_sensor_entry.disabled_by is None
    assert boot_sensor_entry.entity_category is EntityCategory.DIAGNOSTIC

    boot_state = hass.states.get("sensor.unraid_test_boot_device")
    assert boot_state is not None
    assert boot_state.state == "usb"
    assert boot_state.attributes["device"] == "sda1"
    assert boot_state.attributes["filesystem"] == "vfat"
    assert boot_state.attributes["boot_eligible"] is True
    assert boot_state.attributes["enable_boot_transfer"] is True
    assert boot_state.attributes["boot_size_default_mib"] == 16384
    assert boot_state.attributes["array_stopped"] is True
    assert boot_state.attributes["booted_from_flash_with_internal_boot_setup"] is True
    assert boot_state.attributes["candidate_drive_count"] == 2
    assert boot_state.attributes["eligible_candidate_drive_count"] == 1
    assert len(boot_state.attributes["drive_warnings"]) == 2
    # Candidate drive serial numbers must never leak into entity state attributes.
    attrs_json = json.dumps(dict(boot_state.attributes))
    assert "S5GXNX0R999999" not in attrs_json
    assert "SNTINY01" not in attrs_json

    problem_entry = entity_reg.async_get(
        "binary_sensor.unraid_test_boot_flash_internal_setup"
    )
    assert problem_entry is not None
    assert (
        problem_entry.unique_id
        == f"{mock_config_entry.entry_id}_boot_flash_internal_setup"
    )
    assert problem_entry.disabled_by is None
    assert problem_entry.entity_category is EntityCategory.DIAGNOSTIC

    problem_state = hass.states.get(
        "binary_sensor.unraid_test_boot_flash_internal_setup"
    )
    assert problem_state is not None
    assert problem_state.state == STATE_ON
    assert problem_state.attributes["device_class"] == BinarySensorDeviceClass.PROBLEM
    assert problem_state.attributes["device_type"] == "usb"
    assert problem_state.attributes["device"] == "sda1"
    assert problem_state.attributes["boot_eligible"] is True
    assert len(problem_state.attributes["drive_warnings"]) == 2


@pytest.mark.usefixtures(
    "mock_unraid_client_class",
    "mock_unraid_websocket_client_class",
)
async def test_system_boot_legacy_reports_usb_and_no_problem(
    hass: HomeAssistant,
    mock_config_entry: Any,
    mock_async_unraid_client: MagicMock,
) -> None:
    """Legacy /system/boot fallback reports usb boot device and no problem."""
    boot_info = SystemBootInfo.model_validate(json.loads(fixture("system-boot-legacy")))
    mock_async_unraid_client.get_system_boot = AsyncMock(return_value=boot_info)

    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    boot_state = hass.states.get("sensor.unraid_test_boot_device")
    assert boot_state is not None
    assert boot_state.state == "usb"
    assert "boot_eligible" not in boot_state.attributes
    assert boot_state.attributes["candidate_drive_count"] == 0

    problem_state = hass.states.get(
        "binary_sensor.unraid_test_boot_flash_internal_setup"
    )
    assert problem_state is not None
    assert problem_state.state == STATE_OFF


@pytest.mark.usefixtures(
    "mock_unraid_client_class",
    "mock_unraid_websocket_client_class",
)
async def test_system_boot_404_suppressed_creates_no_boot_entities(
    hass: HomeAssistant,
    mock_config_entry: Any,
    mock_async_unraid_client: MagicMock,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Older agents returning 404 on /system/boot are suppressed cleanly with no entities."""
    mock_async_unraid_client.get_system_boot = AsyncMock(
        side_effect=UnraidNotFoundError("Not found", status_code=404)
    )

    with caplog.at_level(logging.DEBUG):
        await hass.config_entries.async_setup(mock_config_entry.entry_id)
        await hass.async_block_till_done()

    coordinator = mock_config_entry.runtime_data.coordinator
    assert coordinator.data.system_boot is None
    assert hass.states.get("sensor.unraid_test_boot_device") is None
    assert (
        hass.states.get("binary_sensor.unraid_test_boot_flash_internal_setup") is None
    )
    assert "Error fetching system boot info" not in caplog.text


@pytest.mark.usefixtures(
    "mock_unraid_client_class",
    "mock_unraid_websocket_client_class",
)
async def test_system_boot_internal_pool_and_unavailable_on_missing_data(
    hass: HomeAssistant,
    mock_config_entry: Any,
    mock_async_unraid_client: MagicMock,
) -> None:
    """Internal ZFS boot pool reports pool metadata and goes unavailable if boot data drops."""
    internal_boot = SystemBootInfo(
        device_type="internal",
        device="nvme0n1p1",
        filesystem="zfs",
        boot_pool="boot",
        boot_pool_type="mirror",
        boot_eligible=True,
        booted_from_flash_with_internal_boot_setup=False,
        candidate_drives=[],
    )
    mock_async_unraid_client.get_system_boot = AsyncMock(return_value=internal_boot)

    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    boot_state = hass.states.get("sensor.unraid_test_boot_device")
    assert boot_state is not None
    assert boot_state.state == "internal"
    assert boot_state.attributes["boot_pool"] == "boot"
    assert boot_state.attributes["boot_pool_type"] == "mirror"

    problem_state = hass.states.get(
        "binary_sensor.unraid_test_boot_flash_internal_setup"
    )
    assert problem_state is not None
    assert problem_state.state == STATE_OFF

    # Simulate temporary /system/boot absence on a subsequent update.
    coordinator = mock_config_entry.runtime_data.coordinator
    coordinator.data.system_boot = None
    coordinator.async_update_listeners()
    await hass.async_block_till_done()

    assert hass.states.get("sensor.unraid_test_boot_device").state == STATE_UNAVAILABLE
    assert (
        hass.states.get("binary_sensor.unraid_test_boot_flash_internal_setup").state
        == STATE_UNAVAILABLE
    )


@pytest.mark.usefixtures(
    "mock_unraid_client_class",
    "mock_unraid_websocket_client_class",
)
async def test_diagnostics_redacts_boot_candidate_drive_serials(
    hass: HomeAssistant,
    mock_config_entry: Any,
    mock_async_unraid_client: MagicMock,
) -> None:
    """Diagnostics redact candidate drive serial numbers (both serial_number and id)."""
    boot_info = SystemBootInfo.model_validate(
        json.loads(fixture("system-boot-eligible"))
    )
    mock_async_unraid_client.get_system_boot = AsyncMock(return_value=boot_info)

    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    diagnostics = await async_get_config_entry_diagnostics(hass, mock_config_entry)
    serialized = json.dumps(diagnostics, default=str)

    assert "S5GXNX0R999999" not in serialized
    assert "SNTINY01" not in serialized

    candidates = diagnostics["coordinator_data"]["system_boot"]["candidate_drives"]
    assert len(candidates) == 2
    assert candidates[0]["serial_number"] == "**REDACTED**"
    assert candidates[0]["id"] == "**REDACTED**"
    assert candidates[0]["model"] == "Samsung SSD 980 PRO 2TB"
    assert candidates[0]["device"] == "nvme1n1"
    assert candidates[0]["eligible"] is True
    assert candidates[1]["serial_number"] == "**REDACTED**"
    assert candidates[1]["id"] == "**REDACTED**"


@pytest.mark.usefixtures(
    "mock_unraid_client_class",
    "mock_unraid_websocket_client_class",
)
async def test_pci_and_usb_inventory_are_strictly_client_only(
    hass: HomeAssistant,
    mock_config_entry: Any,
    mock_async_unraid_client: MagicMock,
) -> None:
    """PCI/USB inventory endpoints are never polled by HA and create zero HA entities."""
    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    mock_async_unraid_client.list_pci_devices.assert_not_called()
    mock_async_unraid_client.list_usb_devices.assert_not_called()

    entity_reg = er.async_get(hass)
    inventory_entities = [
        entry
        for entry in er.async_entries_for_config_entry(
            entity_reg, mock_config_entry.entry_id
        )
        if "_pci" in entry.unique_id or "_usb" in entry.unique_id
    ]
    assert inventory_entities == []

    # Null devices lists normalize cleanly to empty lists.
    empty_pci = PCIDeviceList.model_validate({"devices": None, "count": 0})
    assert empty_pci.devices == []
    empty_usb = USBDeviceList.model_validate({"devices": None, "count": 0})
    assert empty_usb.devices == []

    # USBDevice supports both JSON 'class' alias and Python 'device_class'.
    usb = USBDevice(bus=1, device=2, device_class="09")
    assert usb.device_class == "09"
    assert usb.model_dump(by_alias=True)["class"] == "09"
