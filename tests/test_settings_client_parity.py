# ruff: noqa: S105, S106  # synthetic test tokens
"""Tests for persistent settings, auth token CRUD, and minor client parity (#371)."""

from __future__ import annotations

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from pytest_homeassistant.test_util.aiohttp import AiohttpClientMocker

from custom_components.unraid_management_agent.api import (
    UNSET,
    CreateTokenResponse,
    MQTTPublishResponse,
    ProcessList,
    RevokeTokenResponse,
    SSHSettings,
    SystemTimeSettings,
    TimezoneList,
    TokenInfo,
    TokenListResponse,
    UnraidClient,
    UnraidConflictError,
    UnraidForbiddenError,
    UnraidNotFoundError,
    UnraidValidationError,
    UPSConfig,
    UserScriptExecuteResponse,
)

BASE = "http://192.0.2.10:8043/api/v1"


def _client(hass: HomeAssistant) -> UnraidClient:
    return UnraidClient(
        "192.0.2.10",
        8043,
        session=async_get_clientsession(hass),
        api_token="uma_test_admin_token_0000000000000000",
    )


async def test_get_and_update_system_time(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    """System time settings can be fetched and partially updated."""
    aioclient_mock.get(
        f"{BASE}/settings/time",
        json={
            "current_time": "2026-01-01T00:00:00Z",
            "time_zone": "UTC",
            "use_ntp": True,
            "ntp_running": True,
            "ntp_servers": ["pool.ntp.org", "", "", ""],
            "timestamp": "2026-01-01T00:00:00Z",
        },
    )
    aioclient_mock.put(
        f"{BASE}/settings/time",
        json={
            "current_time": "2026-01-01T00:00:00Z",
            "time_zone": "America/New_York",
            "use_ntp": False,
            "ntp_running": False,
            "ntp_servers": ["", "", "", ""],
            "timestamp": "2026-01-01T00:00:00Z",
        },
    )

    client = _client(hass)
    current = await client.get_system_time()
    assert isinstance(current, SystemTimeSettings)
    assert current.time_zone == "UTC"
    assert current.use_ntp is True
    assert current.ntp_running is True
    assert current.ntp_servers == ["pool.ntp.org", "", "", ""]

    updated = await client.update_system_time(
        time_zone="America/New_York",
        use_ntp=False,
        manual_date_time="2026-04-12 10:30:00",
    )
    assert updated.time_zone == "America/New_York"
    assert updated.use_ntp is False
    assert aioclient_mock.mock_calls[1][2] == {
        "time_zone": "America/New_York",
        "use_ntp": False,
        "manual_date_time": "2026-04-12 10:30:00",
    }


def test_system_time_and_timezone_list_handle_null_slices() -> None:
    """Explicit null Go slices coerce to empty Python lists."""
    settings = SystemTimeSettings.model_validate({"ntp_servers": None})
    assert settings.ntp_servers == []

    tz_list = TimezoneList.model_validate({"timezones": None, "count": 0})
    assert tz_list.timezones == []
    assert tz_list.count == 0


async def test_list_timezones(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    """Selectable Unraid timezones decode value and label entries."""
    aioclient_mock.get(
        f"{BASE}/settings/timezones",
        json={
            "timezones": [
                {"value": "UTC", "label": "(UTC+00:00) Coordinated Universal Time"},
                {
                    "value": "America/New_York",
                    "label": "(UTC-05:00) Eastern Time (US & Canada)",
                },
            ],
            "count": 2,
            "timestamp": "2026-01-01T00:00:00Z",
        },
    )

    result = await _client(hass).list_timezones()
    assert isinstance(result, TimezoneList)
    assert result.count == 2
    assert result.timezones[0].value == "UTC"
    assert result.timezones[1].value == "America/New_York"


async def test_get_and_update_ssh_settings(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    """SSH settings can be fetched, partially updated, and map port conflict 409."""
    aioclient_mock.get(
        f"{BASE}/settings/ssh",
        json={
            "enabled": True,
            "running": True,
            "port": 22,
            "timestamp": "2026-01-01T00:00:00Z",
        },
    )
    aioclient_mock.put(
        f"{BASE}/settings/ssh",
        json={
            "enabled": True,
            "running": True,
            "port": 2222,
            "timestamp": "2026-01-01T00:00:00Z",
        },
    )

    client = _client(hass)
    current = await client.get_ssh_settings()
    assert isinstance(current, SSHSettings)
    assert current.enabled is True
    assert current.port == 22

    updated = await client.update_ssh_settings(port=2222)
    assert updated.port == 2222
    assert aioclient_mock.mock_calls[1][2] == {"port": 2222}

    aioclient_mock.clear_requests()
    aioclient_mock.put(
        f"{BASE}/settings/ssh",
        status=409,
        json={"success": False, "message": "SSH port collides with agent port"},
    )
    with pytest.raises(UnraidConflictError, match="SSH port collides"):
        await client.update_ssh_settings(port=8043)


async def test_get_and_update_ups_config_tristate_override_capacity(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    """UPS config supports tri-state override_ups_capacity: UNSET, int, and None."""
    base_response = {
        "enabled": True,
        "running": True,
        "ups_cable": "usb",
        "custom_ups_cable": "",
        "ups_type": "usb",
        "device": "",
        "override_ups_capacity": 1000,
        "battery_level": 10,
        "minutes": 10,
        "timeout": 0,
        "kill_ups": False,
        "nis_ip": "127.0.0.1",
        "net_server": "on",
        "ups_name": "LabUPS",
        "model_name": "APC Back-UPS 1500",
        "timestamp": "2026-01-01T00:00:00Z",
    }
    aioclient_mock.get(f"{BASE}/settings/ups", json=base_response)
    aioclient_mock.put(f"{BASE}/settings/ups", json=base_response)

    client = _client(hass)
    current = await client.get_ups_config()
    assert isinstance(current, UPSConfig)
    assert current.override_ups_capacity == 1000
    assert current.ups_name == "LabUPS"

    # 1. Omitted (UNSET) -> override_ups_capacity MUST NOT appear in JSON payload
    await client.update_ups_config(battery_level=15)
    assert aioclient_mock.mock_calls[1][2] == {"battery_level": 15}
    assert "override_ups_capacity" not in aioclient_mock.mock_calls[1][2]

    # Explicit UNSET behaves identically to omission
    aioclient_mock.clear_requests()
    aioclient_mock.put(f"{BASE}/settings/ups", json=base_response)
    await client.update_ups_config(override_ups_capacity=UNSET, minutes=12)
    assert aioclient_mock.mock_calls[0][2] == {"minutes": 12}

    # 2. Integer -> override_ups_capacity sent as integer
    aioclient_mock.clear_requests()
    aioclient_mock.put(
        f"{BASE}/settings/ups",
        json={**base_response, "override_ups_capacity": 1500},
    )
    updated_int = await client.update_ups_config(override_ups_capacity=1500)
    assert updated_int.override_ups_capacity == 1500
    assert aioclient_mock.mock_calls[0][2] == {"override_ups_capacity": 1500}

    # 3. Explicit None -> override_ups_capacity sent as JSON null to clear override
    aioclient_mock.clear_requests()
    aioclient_mock.put(
        f"{BASE}/settings/ups",
        json={**base_response, "override_ups_capacity": None, "kill_ups": True},
    )
    cleared = await client.update_ups_config(override_ups_capacity=None, kill_ups=True)
    assert cleared.override_ups_capacity is None
    assert cleared.kill_ups is True
    assert aioclient_mock.mock_calls[0][2] == {
        "override_ups_capacity": None,
        "kill_ups": True,
    }


async def test_settings_updates_map_forbidden_and_validation_errors(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    """403 and 400 responses raise typed client exceptions."""
    client = _client(hass)
    aioclient_mock.put(
        f"{BASE}/settings/time",
        status=403,
        json={"success": False, "message": "Network writes locked"},
    )
    with pytest.raises(UnraidForbiddenError, match="Network writes locked"):
        await client.update_system_time(time_zone="UTC")

    aioclient_mock.put(
        f"{BASE}/settings/ups",
        status=400,
        json={"success": False, "message": "invalid battery_level"},
    )
    with pytest.raises(UnraidValidationError, match="invalid battery_level"):
        await client.update_ups_config(battery_level=999)


async def test_auth_token_list_create_and_revoke(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    """Managed API tokens can be listed, created (201), and revoked (200/409)."""
    client = _client(hass)

    aioclient_mock.get(
        f"{BASE}/auth/tokens",
        json={
            "tokens": [
                {
                    "id": "tok_0000000000000001",
                    "name": "admin-cli",
                    "prefix": "uma_contract",
                    "role": "admin",
                    "created_at": "2026-01-01T00:00:00Z",
                    "revoked": False,
                },
                {
                    "id": "tok_0000000000000002",
                    "name": "home-assistant",
                    "prefix": "uma_contract",
                    "role": "operator",
                    "domains": ["docker", "vm"],
                    "created_at": "2026-01-01T00:00:00Z",
                    "expires_at": "2099-01-01T00:00:00Z",
                    "last_used_at": "2026-01-01T00:00:00Z",
                    "revoked": False,
                },
            ],
            "legacy_api_token_configured": True,
        },
    )

    listed = await client.list_auth_tokens()
    assert isinstance(listed, TokenListResponse)
    assert listed.legacy_api_token_configured is True
    assert len(listed.tokens) == 2
    assert isinstance(listed.tokens[0], TokenInfo)
    assert listed.tokens[0].domains == []
    assert listed.tokens[1].domains == ["docker", "vm"]

    aioclient_mock.clear_requests()
    aioclient_mock.post(
        f"{BASE}/auth/tokens",
        status=201,
        json={
            "token": "uma_secret_one_time_value_1234567890",
            "id": "tok_0000000000000004",
            "name": "automation-docker",
            "prefix": "uma_secret_o",
            "role": "operator",
            "domains": ["docker", "vm"],
            "created_at": "2026-01-01T00:00:00Z",
            "expires_at": "2099-01-01T00:00:00Z",
            "revoked": False,
        },
    )

    created = await client.create_auth_token(
        "automation-docker",
        "operator",
        domains=["docker", "vm"],
        expires_at="2099-01-01T00:00:00Z",
    )
    assert isinstance(created, CreateTokenResponse)
    assert created.token == "uma_secret_one_time_value_1234567890"
    assert created.id == "tok_0000000000000004"
    assert created.role == "operator"
    assert created.domains == ["docker", "vm"]
    assert "uma_secret_one_time_value_1234567890" not in repr(created)
    assert aioclient_mock.mock_calls[0][2] == {
        "name": "automation-docker",
        "role": "operator",
        "domains": ["docker", "vm"],
        "expires_at": "2099-01-01T00:00:00Z",
    }

    aioclient_mock.clear_requests()
    aioclient_mock.delete(
        f"{BASE}/auth/tokens/tok_0000000000000002",
        status=200,
        json={
            "success": True,
            "message": "API token revoked successfully",
            "token": {
                "id": "tok_0000000000000002",
                "name": "home-assistant",
                "prefix": "uma_contract",
                "role": "operator",
                "domains": ["docker", "vm"],
                "created_at": "2026-01-01T00:00:00Z",
                "revoked": True,
            },
            "timestamp": "2000-01-01T00:00:00Z",
        },
    )

    revoked = await client.revoke_auth_token("tok_0000000000000002")
    assert isinstance(revoked, RevokeTokenResponse)
    assert revoked.success is True
    assert revoked.token.revoked is True

    # 409 Conflict last-admin lockout
    aioclient_mock.clear_requests()
    aioclient_mock.delete(
        f"{BASE}/auth/tokens/tok_0000000000000001",
        status=409,
        json={
            "success": False,
            "message": "cannot revoke the last active admin token when no legacy API_TOKEN is configured",
        },
    )
    with pytest.raises(UnraidConflictError, match="last active admin token") as err:
        await client.revoke_auth_token("tok_0000000000000001")
    assert err.value.status_code == 409

    # 404 unknown token
    aioclient_mock.clear_requests()
    aioclient_mock.delete(
        f"{BASE}/auth/tokens/tok_missing",
        status=404,
        json={"success": False, "message": "token not found"},
    )
    with pytest.raises(UnraidNotFoundError, match="token not found"):
        await client.revoke_auth_token("tok_missing")

    # Reject empty or path-traversal token IDs before sending a request
    with pytest.raises(ValueError, match="token_id"):
        await client.revoke_auth_token("")
    with pytest.raises(ValueError, match="token_id"):
        await client.revoke_auth_token("../other")


def test_token_models_handle_null_lists() -> None:
    """Explicit null domains or tokens lists coerce to empty lists."""
    info = TokenInfo.model_validate(
        {
            "id": "tok_1",
            "name": "ro",
            "prefix": "uma_abc",
            "role": "read_only",
            "domains": None,
        }
    )
    assert info.domains == []

    listed = TokenListResponse.model_validate({"tokens": None})
    assert listed.tokens == []
    assert listed.legacy_api_token_configured is False


async def test_execute_user_script_with_and_without_args(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    """execute_user_script preserves legacy payloads and supports optional args."""
    client = _client(hass)

    # Without args: omits "args" key for backward compatibility
    aioclient_mock.post(
        f"{BASE}/user-scripts/backup/execute",
        json={
            "success": True,
            "script_name": "backup",
            "message": "Script executed successfully",
            "pid": 4242,
            "exit_code": 0,
            "output": "done\n",
        },
    )
    res_legacy = await client.execute_user_script("backup")
    assert isinstance(res_legacy, UserScriptExecuteResponse)
    assert res_legacy.success is True
    assert res_legacy.script_name == "backup"
    assert res_legacy.args is None
    assert res_legacy.pid == 4242
    assert res_legacy.exit_code == 0
    assert aioclient_mock.mock_calls[0][2] == {"background": False, "wait": True}

    # With positional args
    aioclient_mock.clear_requests()
    aioclient_mock.post(
        f"{BASE}/user-scripts/backup/execute",
        json={
            "success": True,
            "script_name": "backup",
            "args": ["--dry-run", "/mnt/user/backups"],
            "message": "Script executed successfully",
            "pid": 4243,
            "exit_code": 0,
            "output": "dry-run ok\n",
        },
    )
    res_args = await client.execute_user_script(
        "backup",
        background=False,
        wait=True,
        args=["--dry-run", "/mnt/user/backups"],
    )
    assert res_args.script_name == "backup"
    assert res_args.args == ["--dry-run", "/mnt/user/backups"]
    assert res_args.pid == 4243
    assert res_args.exit_code == 0
    assert aioclient_mock.mock_calls[0][2] == {
        "background": False,
        "wait": True,
        "args": ["--dry-run", "/mnt/user/backups"],
    }


async def test_list_processes_filters_and_pagination(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    """list_processes passes server-side filter/pagination params and decodes metadata."""
    client = _client(hass)
    aioclient_mock.get(
        f"{BASE}/processes",
        json={
            "processes": [
                {
                    "pid": 1234,
                    "user": "root",
                    "cpu_percent": 5.2,
                    "memory_percent": 2.1,
                    "command": "/usr/bin/dockerd",
                }
            ],
            "total_count": 42,
            "offset": 10,
            "limit": 5,
            "has_more": True,
            "compact": True,
            "timestamp": "2026-01-01T00:00:00Z",
        },
    )

    result = await client.list_processes(
        sort_by="memory",
        limit=5,
        name="dockerd",
        command="/usr/bin",
        pid=1234,
        user="root",
        offset=10,
        compact=True,
    )
    assert isinstance(result, ProcessList)
    assert result.total_count == 42
    assert result.offset == 10
    assert result.limit == 5
    assert result.has_more is True
    assert result.compact is True
    query = dict(aioclient_mock.mock_calls[0][1].query)
    assert query == {
        "sort_by": "memory",
        "limit": "5",
        "name": "dockerd",
        "command": "/usr/bin",
        "pid": "1234",
        "user": "root",
        "offset": "10",
        "compact": "true",
    }

    # Explicit compact=False sends "false"
    aioclient_mock.clear_requests()
    aioclient_mock.get(
        f"{BASE}/processes",
        json={"processes": [], "total_count": 0, "offset": 0, "limit": 50},
    )
    await client.list_processes(compact=False)
    assert dict(aioclient_mock.mock_calls[0][1].query) == {"compact": "false"}


async def test_publish_mqtt_message_optional_qos_and_retained(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    """publish_mqtt_message omits unset qos/retained, sends explicit values, validates qos."""
    client = _client(hass)
    aioclient_mock.post(
        f"{BASE}/mqtt/publish",
        json={
            "success": True,
            "message": "Message published",
            "topic": "custom/topic",
            "timestamp": "2026-01-01T00:00:00Z",
        },
    )

    # Default omits optional qos & retained so agent defaults apply
    res = await client.publish_mqtt_message("custom/topic", "hello")
    assert isinstance(res, MQTTPublishResponse)
    assert res.success is True
    assert aioclient_mock.mock_calls[0][2] == {
        "topic": "custom/topic",
        "payload": "hello",
    }

    # Explicit retained and qos
    aioclient_mock.clear_requests()
    aioclient_mock.post(
        f"{BASE}/mqtt/publish",
        json={"success": True, "message": "ok", "topic": "custom/topic"},
    )
    await client.publish_mqtt_message("custom/topic", "hello", retained=True, qos=1)
    assert aioclient_mock.mock_calls[0][2] == {
        "topic": "custom/topic",
        "payload": "hello",
        "retained": True,
        "qos": 1,
    }

    # Positional retained=False stays backward compatible
    aioclient_mock.clear_requests()
    aioclient_mock.post(
        f"{BASE}/mqtt/publish",
        json={"success": True, "message": "ok", "topic": "custom/topic"},
    )
    await client.publish_mqtt_message(
        "custom/topic",
        "hello",
        False,  # noqa: FBT003
        qos=0,
    )
    assert aioclient_mock.mock_calls[0][2] == {
        "topic": "custom/topic",
        "payload": "hello",
        "retained": False,
        "qos": 0,
    }

    # Out-of-range or boolean qos rejected client-side
    for bad_qos in (-1, 3, True):
        with pytest.raises(ValueError, match="qos"):
            await client.publish_mqtt_message("custom/topic", "hello", qos=bad_qos)


async def test_settings_update_full_payload_fields_and_unset_repr(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    """All optional fields on SSH and UPS config updates serialize accurately."""
    assert repr(UNSET) == "UNSET"
    client = _client(hass)

    aioclient_mock.put(
        f"{BASE}/settings/ssh",
        json={"enabled": False, "running": False, "port": 22},
    )
    ssh_res = await client.update_ssh_settings(enabled=False)
    assert ssh_res.enabled is False
    assert aioclient_mock.mock_calls[0][2] == {"enabled": False}

    aioclient_mock.clear_requests()
    aioclient_mock.put(
        f"{BASE}/settings/ups",
        json={"enabled": True, "running": True, "ups_cable": "custom"},
    )
    await client.update_ups_config(
        enabled=True,
        ups_cable="custom",
        custom_ups_cable="940-0625A",
        ups_type="apcsmart",
        device="/dev/ttyS0",
        timeout=300,
    )
    assert aioclient_mock.mock_calls[0][2] == {
        "enabled": True,
        "ups_cable": "custom",
        "custom_ups_cable": "940-0625A",
        "ups_type": "apcsmart",
        "device": "/dev/ttyS0",
        "timeout": 300,
    }


def test_settings_and_token_crud_expose_no_ha_services() -> None:
    """Persistent settings and auth token CRUD remain strictly client-only."""
    from pathlib import Path

    import yaml

    services_yaml = (
        Path(__file__).parent.parent
        / "custom_components"
        / "unraid_management_agent"
        / "services.yaml"
    )
    services = yaml.safe_load(services_yaml.read_text())
    forbidden_fragments = (
        "settings_time",
        "system_time",
        "timezone",
        "ssh_settings",
        "ups_config",
        "auth_token",
        "revoke_token",
        "create_token",
    )
    for name in services:
        for fragment in forbidden_fragments:
            assert fragment not in name
