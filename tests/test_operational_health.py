"""Tests for operational health and array degradation signals (#364)."""

from __future__ import annotations

import json

import pytest
from homeassistant.const import STATE_OFF, STATE_ON, STATE_UNAVAILABLE, EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from custom_components.unraid_management_agent.api.events import (
    ArrayStatusUpdateEvent,
    SystemUpdateEvent,
    parse_event,
)
from custom_components.unraid_management_agent.api.models import ArrayStatus, SystemInfo
from custom_components.unraid_management_agent.const import DOMAIN
from tests.producer_contract import fixture


def test_array_status_model_declares_degradation_fields() -> None:
    """ArrayStatus declares typed optional degradation counts and fs_state."""
    for field_name in (
        "num_disabled_disks",
        "num_invalid_disks",
        "num_missing_disks",
        "num_new_disks",
        "num_mounted_disks",
        "num_unmountable_disks",
        "fs_state",
    ):
        assert field_name in ArrayStatus.model_fields

    # Older payloads omitting these fields default to None
    legacy = ArrayStatus.model_validate({"state": "STARTED", "num_disks": 4})
    assert legacy.num_disabled_disks is None
    assert legacy.num_invalid_disks is None
    assert legacy.num_missing_disks is None
    assert legacy.num_new_disks is None
    assert legacy.num_mounted_disks is None
    assert legacy.num_unmountable_disks is None
    assert legacy.fs_state is None


def test_system_info_model_declares_boot_health_fields() -> None:
    """SystemInfo declares typed nullable boot and config health fields."""
    for field_name in ("safe_mode", "start_mode", "config_valid", "config_error"):
        assert field_name in SystemInfo.model_fields

    # Older payloads omitting these fields default to None
    legacy = SystemInfo.model_validate({"hostname": "tower"})
    assert legacy.safe_mode is None
    assert legacy.start_mode is None
    assert legacy.config_valid is None
    assert legacy.config_error is None


def test_websocket_decodes_array_degraded_and_system_boot_health() -> None:
    """WebSocket envelopes decode array degradation and system boot health fields."""
    array_event = parse_event(
        {
            "event": "array_status_update",
            "timestamp": "2026-01-01T00:00:00Z",
            "data": json.loads(fixture("array-degraded")),
        }
    )
    assert isinstance(array_event, ArrayStatusUpdateEvent)
    assert array_event.data.num_disabled_disks == 1
    assert array_event.data.num_invalid_disks == 1
    assert array_event.data.num_missing_disks == 1
    assert array_event.data.num_new_disks == 0
    assert array_event.data.num_mounted_disks == 7
    assert array_event.data.num_unmountable_disks == 1
    assert array_event.data.fs_state == "Started"

    sys_event = parse_event(
        {
            "event": "system_update",
            "timestamp": "2026-01-01T00:00:00Z",
            "data": json.loads(fixture("system-boot-health")),
        }
    )
    assert isinstance(sys_event, SystemUpdateEvent)
    assert sys_event.data.safe_mode is True
    assert sys_event.data.start_mode == "Normal"
    assert sys_event.data.config_valid is False
    assert sys_event.data.config_error == "invalid"

    omitted_event = parse_event(
        {
            "event": "system_update",
            "timestamp": "2026-01-01T00:00:00Z",
            "data": json.loads(fixture("system-boot-health-omitted")),
        }
    )
    assert isinstance(omitted_event, SystemUpdateEvent)
    assert omitted_event.data.safe_mode is None
    assert omitted_event.data.start_mode is None
    assert omitted_event.data.config_valid is None
    assert omitted_event.data.config_error is None


def _entity_id(hass: HomeAssistant, entry_id: str, domain: str, key: str) -> str | None:
    return er.async_get(hass).async_get_entity_id(domain, DOMAIN, f"{entry_id}_{key}")


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
@pytest.mark.parametrize(
    "degraded_field",
    [
        "num_disabled_disks",
        "num_invalid_disks",
        "num_missing_disks",
        "num_unmountable_disks",
    ],
)
async def test_array_degraded_on_for_each_degradation_count(
    hass: HomeAssistant,
    mock_config_entry,
    mock_async_unraid_client,
    degraded_field: str,
) -> None:
    """Array degraded binary sensor turns on when any degradation count > 0."""
    payload = {
        "state": "STARTED",
        "num_disks": 10,
        "num_data_disks": 8,
        "num_parity_disks": 2,
        "num_disabled_disks": 0,
        "num_invalid_disks": 0,
        "num_missing_disks": 0,
        "num_new_disks": 0,
        "num_mounted_disks": 8,
        "num_unmountable_disks": 0,
        "fs_state": "Started",
        degraded_field: 1,
    }
    mock_async_unraid_client.get_array_status.return_value = ArrayStatus.model_validate(
        payload
    )

    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    entity_id = _entity_id(
        hass, mock_config_entry.entry_id, "binary_sensor", "array_degraded"
    )
    assert entity_id is not None
    reg_entry = er.async_get(hass).async_get(entity_id)
    assert reg_entry is not None
    assert reg_entry.disabled_by is None
    assert reg_entry.entity_category is EntityCategory.DIAGNOSTIC

    state = hass.states.get(entity_id)
    assert state is not None
    assert state.state == STATE_ON
    assert state.attributes["device_class"] == "problem"
    assert state.attributes[degraded_field] == 1
    assert state.attributes["fs_state"] == "Started"


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_array_degraded_off_when_all_degradation_counts_zero(
    hass: HomeAssistant,
    mock_config_entry,
    mock_async_unraid_client,
) -> None:
    """Array degraded binary sensor is off when counts are reported and all zero."""
    mock_async_unraid_client.get_array_status.return_value = ArrayStatus.model_validate(
        {
            "state": "STARTED",
            "num_disks": 10,
            "num_data_disks": 8,
            "num_parity_disks": 2,
            "num_disabled_disks": 0,
            "num_invalid_disks": 0,
            "num_missing_disks": 0,
            "num_new_disks": 1,
            "num_mounted_disks": 7,
            "num_unmountable_disks": 0,
            "fs_state": "Started",
        }
    )

    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    entity_id = _entity_id(
        hass, mock_config_entry.entry_id, "binary_sensor", "array_degraded"
    )
    assert entity_id is not None
    state = hass.states.get(entity_id)
    assert state is not None
    assert state.state == STATE_OFF
    assert state.attributes["num_new_disks"] == 1
    assert state.attributes["num_mounted_disks"] == 7


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_array_degraded_unavailable_when_counts_omitted_on_older_agent(
    hass: HomeAssistant,
    mock_config_entry,
    mock_async_unraid_client,
) -> None:
    """Older agents omitting degradation counts leave array_degraded unavailable."""
    mock_async_unraid_client.get_array_status.return_value = ArrayStatus.model_validate(
        {
            "state": "STARTED",
            "num_disks": 4,
            "num_data_disks": 3,
            "num_parity_disks": 1,
            "parity_valid": True,
        }
    )

    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    entity_id = _entity_id(
        hass, mock_config_entry.entry_id, "binary_sensor", "array_degraded"
    )
    assert entity_id is not None
    state = hass.states.get(entity_id)
    assert state is not None
    assert state.state == STATE_UNAVAILABLE


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_array_degraded_suppressed_on_pool_only_server(
    hass: HomeAssistant,
    mock_config_entry,
    mock_async_unraid_client,
) -> None:
    """Pool-only servers suppress array_degraded and never emit false problems."""
    mock_async_unraid_client.get_array_status.return_value = ArrayStatus.model_validate(
        {
            "state": "STARTED",
            "num_disks": 0,
            "num_data_disks": 0,
            "num_parity_disks": 0,
            "num_disabled_disks": 0,
            "num_invalid_disks": 0,
            "num_missing_disks": 0,
            "num_unmountable_disks": 0,
        }
    )

    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    assert (
        _entity_id(hass, mock_config_entry.entry_id, "binary_sensor", "array_degraded")
        is None
    )


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_safe_mode_and_config_problem_states_when_reported(
    hass: HomeAssistant,
    mock_config_entry,
    mock_async_unraid_client,
) -> None:
    """safe_mode and config_problem report on/off and expose health attributes."""
    mock_async_unraid_client.get_system_info.return_value = SystemInfo.model_validate(
        json.loads(fixture("system-boot-health"))
    )

    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    safe_id = _entity_id(hass, mock_config_entry.entry_id, "binary_sensor", "safe_mode")
    cfg_id = _entity_id(
        hass, mock_config_entry.entry_id, "binary_sensor", "config_problem"
    )
    assert safe_id is not None
    assert cfg_id is not None

    registry = er.async_get(hass)
    for entity_id in (safe_id, cfg_id):
        reg = registry.async_get(entity_id)
        assert reg is not None
        assert reg.disabled_by is None
        assert reg.entity_category is EntityCategory.DIAGNOSTIC

    safe_state = hass.states.get(safe_id)
    assert safe_state is not None
    assert safe_state.state == STATE_ON
    assert safe_state.attributes["device_class"] == "problem"
    assert safe_state.attributes["start_mode"] == "Normal"

    cfg_state = hass.states.get(cfg_id)
    assert cfg_state is not None
    assert cfg_state.state == STATE_ON
    assert cfg_state.attributes["device_class"] == "problem"
    assert cfg_state.attributes["config_error"] == "invalid"
    assert cfg_state.attributes["start_mode"] == "Normal"

    # Now update to healthy boot/config state -> both turn off
    healthy = dict(json.loads(fixture("system-boot-health")))
    healthy["safe_mode"] = False
    healthy["config_valid"] = True
    healthy["config_error"] = ""
    mock_async_unraid_client.get_system_info.return_value = SystemInfo.model_validate(
        healthy
    )
    await mock_config_entry.runtime_data.coordinator.async_refresh()
    await hass.async_block_till_done()

    safe_state = hass.states.get(safe_id)
    cfg_state = hass.states.get(cfg_id)
    assert safe_state is not None
    assert safe_state.state == STATE_OFF
    assert cfg_state is not None
    assert cfg_state.state == STATE_OFF
    assert "config_error" not in cfg_state.attributes


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_safe_mode_and_config_problem_unavailable_when_omitted(
    hass: HomeAssistant,
    mock_config_entry,
    mock_async_unraid_client,
) -> None:
    """Older agents omitting safe_mode/config_valid keep both sensors unavailable."""
    mock_async_unraid_client.get_system_info.return_value = SystemInfo.model_validate(
        json.loads(fixture("system-boot-health-omitted"))
    )

    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    safe_id = _entity_id(hass, mock_config_entry.entry_id, "binary_sensor", "safe_mode")
    cfg_id = _entity_id(
        hass, mock_config_entry.entry_id, "binary_sensor", "config_problem"
    )
    assert safe_id is not None
    assert cfg_id is not None

    safe_state = hass.states.get(safe_id)
    cfg_state = hass.states.get(cfg_id)
    assert safe_state is not None
    assert safe_state.state == STATE_UNAVAILABLE
    assert cfg_state is not None
    assert cfg_state.state == STATE_UNAVAILABLE


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_array_sensor_exposes_degradation_counts_and_fs_state(
    hass: HomeAssistant,
    mock_config_entry,
    mock_async_unraid_client,
) -> None:
    """Array usage sensor exposes degradation counts and fs_state without renaming IDs."""
    mock_async_unraid_client.get_array_status.return_value = ArrayStatus.model_validate(
        json.loads(fixture("array-degraded"))
    )

    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    entity_id = _entity_id(hass, mock_config_entry.entry_id, "sensor", "array_usage")
    assert entity_id == "sensor.unraid_test_array_usage"
    state = hass.states.get(entity_id)
    assert state is not None
    assert state.attributes["num_disabled_disks"] == 1
    assert state.attributes["num_invalid_disks"] == 1
    assert state.attributes["num_missing_disks"] == 1
    assert state.attributes["num_new_disks"] == 0
    assert state.attributes["num_mounted_disks"] == 7
    assert state.attributes["num_unmountable_disks"] == 1
    assert state.attributes["fs_state"] == "Started"

    # Older payloads omitting these fields do not add None attributes
    mock_async_unraid_client.get_array_status.return_value = ArrayStatus.model_validate(
        {
            "state": "STARTED",
            "num_disks": 4,
            "num_data_disks": 3,
            "num_parity_disks": 1,
            "used_percent": 40.0,
        }
    )
    await mock_config_entry.runtime_data.coordinator.async_refresh()
    await hass.async_block_till_done()

    state = hass.states.get(entity_id)
    assert state is not None
    for attr in (
        "num_disabled_disks",
        "num_invalid_disks",
        "num_missing_disks",
        "num_new_disks",
        "num_mounted_disks",
        "num_unmountable_disks",
        "fs_state",
    ):
        assert attr not in state.attributes


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_system_status_sensor_exposes_boot_and_config_health_attributes(
    hass: HomeAssistant,
    mock_config_entry,
    mock_async_unraid_client,
) -> None:
    """System status sensor exposes boot/config health attributes without renaming IDs."""
    mock_async_unraid_client.get_system_info.return_value = SystemInfo.model_validate(
        json.loads(fixture("system-boot-health"))
    )

    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    entity_id = _entity_id(hass, mock_config_entry.entry_id, "sensor", "system_status")
    assert entity_id == "sensor.tower_system_status"
    state = hass.states.get(entity_id)
    assert state is not None
    assert state.attributes["safe_mode"] is True
    assert state.attributes["start_mode"] == "Normal"
    assert state.attributes["config_valid"] is False
    assert state.attributes["config_error"] == "invalid"

    # Older payloads omitting these fields leave them absent
    mock_async_unraid_client.get_system_info.return_value = SystemInfo.model_validate(
        json.loads(fixture("system-boot-health-omitted"))
    )
    await mock_config_entry.runtime_data.coordinator.async_refresh()
    await hass.async_block_till_done()

    state = hass.states.get(entity_id)
    assert state is not None
    for attr in ("safe_mode", "start_mode", "config_valid", "config_error"):
        assert attr not in state.attributes


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_array_degraded_becomes_unavailable_if_array_becomes_pool_only(
    hass: HomeAssistant,
    mock_config_entry,
    mock_async_unraid_client,
) -> None:
    """An existing array_degraded sensor goes unavailable if array transitions to pool-only."""
    mock_async_unraid_client.get_array_status.return_value = ArrayStatus.model_validate(
        json.loads(fixture("array-degraded"))
    )

    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    entity_id = _entity_id(
        hass, mock_config_entry.entry_id, "binary_sensor", "array_degraded"
    )
    assert entity_id is not None
    state = hass.states.get(entity_id)
    assert state is not None
    assert state.state == STATE_ON

    mock_async_unraid_client.get_array_status.return_value = ArrayStatus.model_validate(
        {
            "state": "STARTED",
            "num_disks": 0,
            "num_data_disks": 0,
            "num_parity_disks": 0,
            "num_disabled_disks": 1,
        }
    )
    await mock_config_entry.runtime_data.coordinator.async_refresh()
    await hass.async_block_till_done()

    state = hass.states.get(entity_id)
    assert state is not None
    assert state.state == STATE_UNAVAILABLE


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_safe_mode_omits_empty_start_mode_and_handles_missing_data(
    hass: HomeAssistant,
    mock_config_entry,
    mock_async_unraid_client,
) -> None:
    """Empty start_mode is omitted and missing data produces unavailable/empty attrs."""
    mock_async_unraid_client.get_system_info.return_value = SystemInfo.model_validate(
        {"hostname": "tower", "safe_mode": False, "start_mode": ""}
    )

    await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    safe_id = _entity_id(hass, mock_config_entry.entry_id, "binary_sensor", "safe_mode")
    assert safe_id is not None
    state = hass.states.get(safe_id)
    assert state is not None
    assert state.state == STATE_OFF
    assert "start_mode" not in state.attributes
