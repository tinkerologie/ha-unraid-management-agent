"""Tests for kernel disk metadata, assignable disks, and array slot assignment (#368)."""

from __future__ import annotations

import json
import logging
from typing import Any
from unittest.mock import AsyncMock, MagicMock

import pytest
from homeassistant.const import STATE_UNAVAILABLE, EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from custom_components.unraid_management_agent.api.client import UnraidClient
from custom_components.unraid_management_agent.api.events import (
    DiskListUpdateEvent,
    parse_event,
)
from custom_components.unraid_management_agent.api.exceptions import (
    UnraidAPIError,
    UnraidConflictError,
    UnraidForbiddenError,
    UnraidNotFoundError,
)
from custom_components.unraid_management_agent.api.models import (
    ArraySlotAssignmentResponse,
    ArraySlotAssignRequest,
    ArraySlotUnassignRequest,
    AssignableDiskList,
    DiskInfo,
    DiskPartition,
)
from custom_components.unraid_management_agent.const import DOMAIN
from custom_components.unraid_management_agent.diagnostics import (
    async_get_config_entry_diagnostics,
)
from tests.producer_contract import fixture, request


def _disks_with_kernel_metadata() -> list[DiskInfo]:
    """Return DiskInfo instances parsed from the upstream disks-metadata fixture."""
    raw = json.loads(fixture("disks-metadata"))
    return [DiskInfo.model_validate(item) for item in raw]


def test_disk_info_decodes_kernel_metadata_and_partitions_via_rest_and_ws() -> None:
    """DiskInfo decodes firmware, interface, sector size, and raw/formatted partitions."""
    disks = _disks_with_kernel_metadata()
    assert len(disks) == 3

    parity = disks[0]
    assert parity.firmware_revision == "85.00A85"
    assert parity.interface_type == "sata"
    assert parity.bytes_per_sector == 512
    assert parity.partitions is not None
    assert len(parity.partitions) == 1
    assert isinstance(parity.partitions[0], DiskPartition)
    assert parity.partitions[0].name == "sdb1"
    assert parity.partitions[0].fs_type is None
    assert parity.partitions[0].size_bytes == 16000900611584
    assert parity.partitions[0].part_label is None
    assert parity.partitions[0].part_type == "0fc63daf-8483-4772-8e79-3d69d8477de4"

    cache = disks[1]
    assert cache.firmware_revision == "5B2QGXA7"
    assert cache.interface_type == "nvme"
    assert cache.bytes_per_sector == 4096
    assert cache.partitions is not None
    assert cache.partitions[0].fs_type == "btrfs"
    assert cache.partitions[0].part_label == "cache_pool"

    empty_slot = disks[2]
    assert empty_slot.firmware_revision is None
    assert empty_slot.interface_type is None
    assert empty_slot.bytes_per_sector is None
    assert empty_slot.partitions is None

    event = parse_event(json.loads(fixture("disks-metadata-event")))
    assert isinstance(event, DiskListUpdateEvent)
    assert len(event.data) == 3
    assert event.data[0].firmware_revision == "85.00A85"
    assert event.data[0].partitions is not None
    assert event.data[0].partitions[0].fs_type is None
    assert event.data[1].partitions is not None
    assert event.data[1].partitions[0].fs_type == "btrfs"


@pytest.mark.usefixtures(
    "mock_unraid_client_class",
    "mock_unraid_websocket_client_class",
)
async def test_disk_sensors_expose_kernel_metadata_without_changing_identities(
    hass: HomeAssistant,
    mock_config_entry: Any,
    mock_async_unraid_client: MagicMock,
) -> None:
    """Existing disk sensors expose kernel metadata attributes with unchanged IDs."""
    mock_async_unraid_client.list_disks = AsyncMock(
        return_value=_disks_with_kernel_metadata()
    )

    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    entity_reg = er.async_get(hass)

    parity_health_id = entity_reg.async_get_entity_id(
        "sensor",
        "unraid_management_agent",
        f"{mock_config_entry.entry_id}_disk_WDC_WD160EDGZ-11B2DA0_PARITY0_health",
    )
    assert parity_health_id is not None
    parity_health = hass.states.get(parity_health_id)
    assert parity_health is not None
    assert parity_health.attributes["firmware_revision"] == "85.00A85"
    assert parity_health.attributes["interface_type"] == "sata"
    assert parity_health.attributes["bytes_per_sector"] == 512
    assert parity_health.attributes["partition_count"] == 1
    assert parity_health.attributes["partitions"] == [
        {
            "name": "sdb1",
            "size_bytes": 16000900611584,
            "part_type": "0fc63daf-8483-4772-8e79-3d69d8477de4",
        }
    ]

    cache_usage_id = entity_reg.async_get_entity_id(
        "sensor",
        "unraid_management_agent",
        f"{mock_config_entry.entry_id}_disk_Samsung_SSD_980_PRO_2TB_CACHE0_usage",
    )
    assert cache_usage_id is not None
    cache_usage = hass.states.get(cache_usage_id)
    assert cache_usage is not None
    assert cache_usage.attributes["firmware_revision"] == "5B2QGXA7"
    assert cache_usage.attributes["interface_type"] == "nvme"
    assert cache_usage.attributes["bytes_per_sector"] == 4096
    assert cache_usage.attributes["partition_count"] == 1
    assert cache_usage.attributes["partitions"] == [
        {
            "name": "nvme0n1p1",
            "fs_type": "btrfs",
            "size_bytes": 2000397885440,
            "part_label": "cache_pool",
            "part_type": "0fc63daf-8483-4772-8e79-3d69d8477de4",
        }
    ]

    # Empty slot omits kernel metadata attributes cleanly.
    empty_health_id = entity_reg.async_get_entity_id(
        "sensor",
        "unraid_management_agent",
        f"{mock_config_entry.entry_id}_disk_disk3_health",
    )
    assert empty_health_id is not None
    empty_health = hass.states.get(empty_health_id)
    assert empty_health is not None
    assert "firmware_revision" not in empty_health.attributes
    assert "interface_type" not in empty_health.attributes
    assert "bytes_per_sector" not in empty_health.attributes
    assert "partitions" not in empty_health.attributes


@pytest.mark.usefixtures(
    "mock_unraid_client_class",
    "mock_unraid_websocket_client_class",
)
async def test_assignable_disks_sensor_populated_and_redacts_serials_in_attrs(
    hass: HomeAssistant,
    mock_config_entry: Any,
    mock_async_unraid_client: MagicMock,
) -> None:
    """assignable_disks diagnostic sensor reports count and safe metadata (no serials)."""
    assignable = AssignableDiskList.model_validate(
        json.loads(fixture("disks-assignable"))
    )
    mock_async_unraid_client.list_assignable_disks = AsyncMock(return_value=assignable)

    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    entity_reg = er.async_get(hass)
    reg_entry = entity_reg.async_get("sensor.unraid_test_assignable_disks")
    assert reg_entry is not None
    assert reg_entry.unique_id == f"{mock_config_entry.entry_id}_assignable_disks"
    assert reg_entry.disabled_by is None
    assert reg_entry.entity_category is EntityCategory.DIAGNOSTIC

    state = hass.states.get("sensor.unraid_test_assignable_disks")
    assert state is not None
    assert state.state == "2"
    disks_attr = state.attributes["disks"]
    assert len(disks_attr) == 2
    assert disks_attr[0]["name"] == "dev1"
    assert disks_attr[0]["device"] == "sde"
    assert disks_attr[0]["model"] == "WDC WD120EFBX-68B0EN0"
    assert disks_attr[0]["interface_type"] == "sata"
    assert disks_attr[0]["bytes_per_sector"] == 512
    assert disks_attr[0]["firmware_revision"] == "83.00A83"
    assert disks_attr[0]["partition_count"] == 1
    assert disks_attr[1]["device"] == "nvme1n1"
    assert disks_attr[1]["partition_count"] == 0

    # Serial numbers and serial-bearing IDs must never leak into state attributes.
    attrs_json = json.dumps(dict(state.attributes))
    assert "WD-WMC4N0123456" not in attrs_json
    assert "S5GXNX0R999999" not in attrs_json
    assert "serial_number" not in attrs_json
    assert "WDC_WD120EFBX-68B0EN0_WD-WMC4N0123456" not in attrs_json

    # Dropping assignable_disks on a subsequent refresh marks the sensor unavailable.
    coordinator = mock_config_entry.runtime_data.coordinator
    coordinator.data.assignable_disks = None
    coordinator.async_update_listeners()
    await hass.async_block_till_done()

    updated = hass.states.get("sensor.unraid_test_assignable_disks")
    assert updated is not None
    assert updated.state == STATE_UNAVAILABLE


@pytest.mark.usefixtures(
    "mock_unraid_client_class",
    "mock_unraid_websocket_client_class",
)
async def test_assignable_disks_sensor_empty_list_reports_zero(
    hass: HomeAssistant,
    mock_config_entry: Any,
    mock_async_unraid_client: MagicMock,
) -> None:
    """An empty 200 OK assignable disks list creates the sensor with count 0."""
    empty = AssignableDiskList.model_validate(
        json.loads(fixture("disks-assignable-empty"))
    )
    mock_async_unraid_client.list_assignable_disks = AsyncMock(return_value=empty)

    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    state = hass.states.get("sensor.unraid_test_assignable_disks")
    assert state is not None
    assert state.state == "0"
    assert state.attributes["disks"] == []

    # Null disks slice normalizes cleanly to empty list.
    null_list = AssignableDiskList.model_validate({"disks": None, "count": 0})
    assert null_list.disks == []


@pytest.mark.usefixtures(
    "mock_unraid_client_class",
    "mock_unraid_websocket_client_class",
)
@pytest.mark.parametrize(
    "error",
    [
        UnraidNotFoundError("Not found", status_code=404),
        UnraidAPIError("Assignable disks source unavailable", status_code=503),
    ],
)
async def test_assignable_disks_degrades_gracefully_on_404_and_503(
    hass: HomeAssistant,
    mock_config_entry: Any,
    mock_async_unraid_client: MagicMock,
    caplog: pytest.LogCaptureFixture,
    error: Exception,
) -> None:
    """404 on older agents and 503 on unreadable devs.ini suppress sensor cleanly."""
    mock_async_unraid_client.list_assignable_disks = AsyncMock(side_effect=error)

    with caplog.at_level(logging.DEBUG):
        await hass.config_entries.async_setup(mock_config_entry.entry_id)
        await hass.async_block_till_done()

    coordinator = mock_config_entry.runtime_data.coordinator
    assert coordinator.data.assignable_disks is None
    assert hass.states.get("sensor.unraid_test_assignable_disks") is None
    assert "Error fetching assignable disks" not in caplog.text


@pytest.mark.usefixtures(
    "mock_unraid_client_class",
    "mock_unraid_websocket_client_class",
)
async def test_diagnostics_redacts_assignable_disk_serials_and_ids(
    hass: HomeAssistant,
    mock_config_entry: Any,
    mock_async_unraid_client: MagicMock,
) -> None:
    """Diagnostics redact assignable disk serial numbers and serial-bearing IDs."""
    assignable = AssignableDiskList.model_validate(
        json.loads(fixture("disks-assignable"))
    )
    mock_async_unraid_client.list_assignable_disks = AsyncMock(return_value=assignable)

    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    diagnostics = await async_get_config_entry_diagnostics(hass, mock_config_entry)
    serialized = json.dumps(diagnostics, default=str)

    assert "WD-WMC4N0123456" not in serialized
    assert "S5GXNX0R999999" not in serialized

    diag_disks = diagnostics["coordinator_data"]["assignable_disks"]["disks"]
    assert len(diag_disks) == 2
    assert diag_disks[0]["serial_number"] == "**REDACTED**"
    assert diag_disks[0]["id"] == "**REDACTED**"
    assert diag_disks[0]["model"] == "WDC WD120EFBX-68B0EN0"
    assert diag_disks[0]["device"] == "sde"
    assert diag_disks[1]["serial_number"] == "**REDACTED**"
    assert diag_disks[1]["id"] == "**REDACTED**"


async def test_assign_and_unassign_array_slot_payloads_and_error_handling() -> None:
    """Client assign/unassign array slot methods send exact payloads and map errors."""
    # Default assign sends only disk_id (false booleans omitted like Go omitempty).
    assigned = await request(
        "array-slot-assign",
        "assign_array_slot",
        "disk1",
        "WDC_WD120EFBX-68B0EN0_ASSIGN1",
        expected_json={"disk_id": "WDC_WD120EFBX-68B0EN0_ASSIGN1"},
    )
    assert isinstance(assigned, ArraySlotAssignmentResponse)
    assert assigned.slot == "disk1"
    assert assigned.idx == 1
    assert assigned.role == "data"
    assert assigned.disk_id == "WDC_WD120EFBX-68B0EN0_ASSIGN1"
    assert assigned.device == "sde"

    # Explicit force and allow_parity flags are serialized cleanly.
    await request(
        "array-slot-assign",
        "assign_array_slot",
        "disk1",
        "WDC_WD120EFBX-68B0EN0_ASSIGN1",
        kwargs={"force": True, "allow_parity": True},
        expected_json={
            "disk_id": "WDC_WD120EFBX-68B0EN0_ASSIGN1",
            "force": True,
            "allow_parity": True,
        },
    )

    # Default unassign sends no JSON body; allow_parity=True sends {"allow_parity": True}.
    unassigned = await request(
        "array-slot-unassign",
        "unassign_array_slot",
        "disk2",
        expected_json=None,
    )
    assert isinstance(unassigned, ArraySlotAssignmentResponse)
    assert unassigned.slot == "disk2"
    assert unassigned.disk_id == ""
    assert unassigned.device == ""

    await request(
        "array-slot-unassign",
        "unassign_array_slot",
        "disk2",
        kwargs={"allow_parity": True},
        expected_json={"allow_parity": True},
    )

    # 409 Conflict (parity protection) raises UnraidConflictError.
    with pytest.raises(UnraidConflictError, match="allow_parity=true") as conflict:
        await request(
            "array-slot-parity-conflict",
            "assign_array_slot",
            "parity2",
            "WDC_WD160EDGZ-11B2DA0_PARITY2",
        )
    assert conflict.value.status_code == 409

    # 403 Forbidden (missing verified bearer / read-only) raises UnraidForbiddenError.
    client = UnraidClient("unraid.invalid")
    client._request = AsyncMock(
        side_effect=UnraidForbiddenError(
            "Array slot assignment requires a verified bearer API token",
            status_code=403,
        )
    )
    with pytest.raises(UnraidForbiddenError) as forbidden:
        await client.assign_array_slot("disk1", "WDC_WD120EFBX-68B0EN0_ASSIGN1")
    assert forbidden.value.status_code == 403

    with pytest.raises(UnraidForbiddenError):
        await client.unassign_array_slot("disk2")

    # Request models validate cleanly.
    assign_req = ArraySlotAssignRequest(
        disk_id="WDC_WD120EFBX-68B0EN0_ASSIGN1", force=True
    )
    assert assign_req.disk_id == "WDC_WD120EFBX-68B0EN0_ASSIGN1"
    assert assign_req.force is True
    assert assign_req.allow_parity is False
    unassign_req = ArraySlotUnassignRequest(allow_parity=True)
    assert unassign_req.allow_parity is True


async def test_array_slot_client_rejects_invalid_slot_and_disk_id() -> None:
    """Client validates slot name and disk_id before issuing requests."""
    client = UnraidClient("unraid.invalid")
    client._request = AsyncMock()

    for bad_slot in ("", " ", "../parity", "disk1/../../etc", "disk 1"):
        with pytest.raises(ValueError, match="slot"):
            await client.assign_array_slot(bad_slot, "DISK_ID_1")
        with pytest.raises(ValueError, match="slot"):
            await client.unassign_array_slot(bad_slot)

    for bad_disk_id in ("", "   "):
        with pytest.raises(ValueError, match="disk_id"):
            await client.assign_array_slot("disk1", bad_disk_id)

    client._request.assert_not_called()


@pytest.mark.usefixtures(
    "mock_unraid_client_class",
    "mock_unraid_websocket_client_class",
)
async def test_array_slot_assignment_has_zero_ha_buttons_or_services(
    hass: HomeAssistant,
    mock_config_entry: Any,
    mock_async_unraid_client: MagicMock,
) -> None:
    """Array slot assignment is strictly client-only with no HA buttons or services."""
    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    services = hass.services.async_services_for_domain(DOMAIN)
    slot_services = [name for name in services if "slot" in name]
    assert slot_services == []

    entity_reg = er.async_get(hass)
    slot_entities = [
        entry
        for entry in er.async_entries_for_config_entry(
            entity_reg, mock_config_entry.entry_id
        )
        if "slot" in entry.unique_id
    ]
    assert slot_entities == []
    mock_async_unraid_client.assign_array_slot.assert_not_called()
    mock_async_unraid_client.unassign_array_slot.assert_not_called()
