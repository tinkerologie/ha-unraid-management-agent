# ruff: noqa: S106, S107  # synthetic test tokens
"""Tests for scoped RBAC tokens, runtime read-only enforcement, and 403 handling."""

from __future__ import annotations

from typing import Self
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import websockets.datastructures
import websockets.exceptions
import websockets.frames
import websockets.http11
from homeassistant import config_entries
from homeassistant.components.update import UpdateEntityFeature
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_API_TOKEN, CONF_HOST
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, HomeAssistantError
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant.common import MockConfigEntry

from custom_components.unraid_management_agent.api import (
    AuthMeResponse,
    UnraidAuthenticationError,
    UnraidForbiddenError,
    UnraidNotFoundError,
    UnraidWebSocketClient,
)
from custom_components.unraid_management_agent.api.models import (
    ContainerUpdateInfo,
    ContainerUpdatesResult,
    FanControlStatus,
    FanDevice,
    UserScript,
)
from custom_components.unraid_management_agent.const import (
    CONF_ENABLE_CONTAINER_UPDATES,
    CONF_ENABLE_FAN_CONTROL,
    CONF_READ_ONLY,
    DOMAIN,
)

from .const import MOCK_CONFIG, MOCK_OPTIONS


def _scoped_entry(
    hass: HomeAssistant,
    *,
    token: str | None = "uma_scoped_test_token_1234567890",
    options: dict | None = None,
    entry_id: str = "rbac_entry_id",
) -> MockConfigEntry:
    data = {**MOCK_CONFIG}
    if token is not None:
        data[CONF_API_TOKEN] = token
    entry = MockConfigEntry(
        domain=DOMAIN,
        title=f"Unraid ({MOCK_CONFIG[CONF_HOST]})",
        data=data,
        options={**MOCK_OPTIONS, **(options or {})},
        entry_id=entry_id,
    )
    entry.add_to_hass(hass)
    return entry


def _domains(hass: HomeAssistant, entry_id: str) -> set[str]:
    registry = er.async_get(hass)
    return {e.domain for e in er.async_entries_for_config_entry(registry, entry_id)}


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_read_only_token_suppresses_controls_without_mutating_option(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """A read_only token suppresses control platforms without touching CONF_READ_ONLY."""
    mock_async_unraid_client.get_auth_me = AsyncMock(
        return_value=AuthMeResponse(
            id="tok_ro",
            name="ha-monitor",
            role="read_only",
            domains=[],
            legacy=False,
        )
    )
    mock_async_unraid_client.check_all_container_updates = AsyncMock(
        return_value=ContainerUpdatesResult(
            containers=[
                ContainerUpdateInfo(
                    container_name="plex",
                    image="linuxserver/plex:latest",
                    update_available=True,
                )
            ],
            total_count=1,
            updates_available=1,
        )
    )
    entry = _scoped_entry(
        hass,
        options={CONF_READ_ONLY: False, CONF_ENABLE_CONTAINER_UPDATES: True},
    )

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    # Monitoring entities exist, control platforms are suppressed
    domains = _domains(hass, entry.entry_id)
    assert "sensor" in domains
    assert "binary_sensor" in domains
    assert "update" in domains
    assert not domains & {"switch", "button", "number"}

    # Stored read-only option is never mutated
    assert entry.options.get(CONF_READ_ONLY) is False
    assert entry.runtime_data.coordinator.is_token_read_only is True

    # Container update entity does not advertise INSTALL
    update_states = [
        state for state in hass.states.async_all("update") if "plex" in state.entity_id
    ]
    assert update_states
    for state in update_states:
        features = state.attributes.get("supported_features", 0)
        assert not (features & UpdateEntityFeature.INSTALL)

    # Service actions are refused with translated insufficient_permissions and no reauth
    with pytest.raises(HomeAssistantError) as err:
        await hass.services.async_call(
            DOMAIN, "vm_stop", {"vm_id": "Windows 10"}, blocking=True
        )
    assert err.value.translation_domain == DOMAIN
    assert err.value.translation_key == "insufficient_permissions"
    mock_async_unraid_client.stop_vm.assert_not_called()
    assert not hass.config_entries.flow.async_progress_by_handler(DOMAIN)


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_upgrading_read_only_token_restores_controls(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """Upgrading a read_only token to admin restores control platforms cleanly."""
    mock_async_unraid_client.get_auth_me = AsyncMock(
        return_value=AuthMeResponse(
            id="tok_ro", name="ro", role="read_only", domains=[], legacy=False
        )
    )
    entry = _scoped_entry(hass, options={CONF_READ_ONLY: False})
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert not _domains(hass, entry.entry_id) & {"switch", "button", "number"}
    assert entry.options.get(CONF_READ_ONLY) is False

    # Upgrade token to admin and reload
    mock_async_unraid_client.get_auth_me = AsyncMock(
        return_value=AuthMeResponse(
            id="tok_admin", name="admin", role="admin", domains=[], legacy=False
        )
    )
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()

    assert {"switch", "button"} <= _domains(hass, entry.entry_id)
    assert entry.options.get(CONF_READ_ONLY) is False


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_auth_me_404_degrades_to_unrestricted(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """Older Management Agents returning 404 on /auth/me latch unsupported until reload."""
    mock_async_unraid_client.get_auth_me = AsyncMock(
        side_effect=UnraidNotFoundError("Not found", status_code=404)
    )
    entry = _scoped_entry(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert entry.state is ConfigEntryState.LOADED
    assert entry.runtime_data.coordinator.auth_me is None
    assert entry.runtime_data.coordinator.is_token_read_only is False
    assert {"switch", "button"} <= _domains(hass, entry.entry_id)
    assert not hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert mock_async_unraid_client.get_auth_me.await_count == 1

    # Subsequent refreshes must not keep polling /auth/me every 30s
    await entry.runtime_data.coordinator.async_refresh()
    await hass.async_block_till_done()
    assert mock_async_unraid_client.get_auth_me.await_count == 1

    # Reload creates a new coordinator instance and checks /auth/me again
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert mock_async_unraid_client.get_auth_me.await_count == 2


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_unauthenticated_server_skips_auth_me(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """A server configured without an API token does not call /auth/me."""
    mock_async_unraid_client.get_auth_me = AsyncMock(
        side_effect=UnraidAuthenticationError("Unauthorized", status_code=401)
    )
    entry = _scoped_entry(hass, token=None)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert entry.state is ConfigEntryState.LOADED
    mock_async_unraid_client.get_auth_me.assert_not_awaited()
    assert entry.runtime_data.coordinator.auth_me is None
    assert {"switch", "button"} <= _domains(hass, entry.entry_id)


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_service_403_raises_insufficient_permissions_without_reauth(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """A 403 Forbidden on a service call raises translated HomeAssistantError, no reauth."""
    mock_async_unraid_client.get_auth_me = AsyncMock(
        return_value=AuthMeResponse(
            id="tok_op",
            name="docker-op",
            role="operator",
            domains=["docker"],
            legacy=False,
        )
    )
    mock_async_unraid_client.stop_vm = AsyncMock(
        side_effect=UnraidForbiddenError(
            "Forbidden: insufficient token permissions", status_code=403
        )
    )
    entry = _scoped_entry(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    with pytest.raises(HomeAssistantError) as err:
        await hass.services.async_call(
            DOMAIN, "vm_stop", {"vm_id": "Windows 10"}, blocking=True
        )
    assert err.value.translation_domain == DOMAIN
    assert err.value.translation_key == "insufficient_permissions"
    assert err.value.translation_placeholders == {"title": entry.title}
    assert not hass.config_entries.flow.async_progress_by_handler(DOMAIN)


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_control_entities_403_raise_insufficient_permissions_without_reauth(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """Switches, buttons, and numbers map 403 Forbidden to insufficient_permissions."""
    forbidden = UnraidForbiddenError(
        "Forbidden: insufficient token permissions", status_code=403
    )
    mock_async_unraid_client.get_auth_me = AsyncMock(
        return_value=AuthMeResponse(
            id="tok_op",
            name="docker-op",
            role="operator",
            domains=["docker"],
            legacy=False,
        )
    )
    mock_async_unraid_client.get_fan_status = AsyncMock(
        return_value=FanControlStatus(
            fans=[
                FanDevice(id="fan1", name="CPU Fan", controllable=True, pwm_percent=50)
            ]
        )
    )
    mock_async_unraid_client.list_user_scripts = AsyncMock(
        return_value=[UserScript(name="backup", description="Backup script")]
    )
    mock_async_unraid_client.start_container = AsyncMock(side_effect=forbidden)
    mock_async_unraid_client.start_vm = AsyncMock(side_effect=forbidden)
    mock_async_unraid_client.start_parity_check = AsyncMock(side_effect=forbidden)
    mock_async_unraid_client.set_fan_speed = AsyncMock(side_effect=forbidden)

    entry = _scoped_entry(hass, options={CONF_ENABLE_FAN_CONTROL: True})
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    # Container switch 403
    container_switches = [
        s.entity_id for s in hass.states.async_all("switch") if "plex" in s.entity_id
    ]
    assert container_switches
    with pytest.raises(HomeAssistantError) as err:
        await hass.services.async_call(
            "switch", "turn_on", {"entity_id": container_switches[0]}, blocking=True
        )
    assert err.value.translation_key == "insufficient_permissions"

    # VM switch 403
    vm_switches = [
        s.entity_id for s in hass.states.async_all("switch") if "windows" in s.entity_id
    ]
    assert vm_switches
    with pytest.raises(HomeAssistantError) as err:
        await hass.services.async_call(
            "switch", "turn_on", {"entity_id": vm_switches[0]}, blocking=True
        )
    assert err.value.translation_key == "insufficient_permissions"

    # Parity check button 403
    parity_buttons = [
        s.entity_id
        for s in hass.states.async_all("button")
        if "parity_check" in s.entity_id and "start" in s.entity_id
    ]
    assert parity_buttons
    with pytest.raises(HomeAssistantError) as err:
        await hass.services.async_call(
            "button", "press", {"entity_id": parity_buttons[0]}, blocking=True
        )
    assert err.value.translation_key == "insufficient_permissions"

    # Fan speed number 403
    fan_numbers = [s.entity_id for s in hass.states.async_all("number")]
    assert fan_numbers
    with pytest.raises(HomeAssistantError) as err:
        await hass.services.async_call(
            "number",
            "set_value",
            {"entity_id": fan_numbers[0], "value": 75},
            blocking=True,
        )
    assert err.value.translation_key == "insufficient_permissions"

    # Zero reauth flows triggered by 403
    flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert not any(
        f["context"]["source"] == config_entries.SOURCE_REAUTH for f in flows
    )


def _ws_401_error() -> websockets.exceptions.InvalidStatus:
    response = websockets.http11.Response(
        401, "Unauthorized", websockets.datastructures.Headers()
    )
    return websockets.exceptions.InvalidStatus(response)


async def test_ws_401_handshake_stops_immediately_without_retries() -> None:
    """HTTP 401 on WS handshake fires on_auth_error and stops without retrying."""
    auth_errors: list[Exception] = []
    reconnect_failed = MagicMock()
    on_close = MagicMock()

    ws_client = UnraidWebSocketClient(
        "192.0.2.10",
        8043,
        api_token="uma_revoked_token_1234",
        on_auth_error=auth_errors.append,
        on_reconnect_failed=reconnect_failed,
        on_close=on_close,
        auto_reconnect=True,
        reconnect_delays=[1, 2, 5],
        max_retries=10,
    )

    connect_mock = MagicMock(side_effect=_ws_401_error())
    with (
        patch("websockets.connect", connect_mock),
        patch("asyncio.sleep", new_callable=AsyncMock) as sleep_mock,
    ):
        await ws_client.start()

    assert connect_mock.call_count == 1
    sleep_mock.assert_not_awaited()
    assert len(auth_errors) == 1
    assert isinstance(auth_errors[0], UnraidAuthenticationError)
    reconnect_failed.assert_not_called()
    on_close.assert_called_once()


@pytest.mark.parametrize(
    ("code", "reason"),
    [
        (1008, "token revoked"),
        (4001, "unauthorized"),
        (4401, ""),
    ],
)
async def test_ws_auth_close_frame_stops_immediately_without_retries(
    code: int, reason: str
) -> None:
    """An auth-revocation close frame stops retries and invokes on_auth_error."""
    auth_errors: list[Exception] = []
    reconnect_failed = MagicMock()

    class _ClosingWS:
        async def __aenter__(self) -> Self:
            return self

        async def __aexit__(self, *args: object) -> None:
            return None

        async def send(self, _data: str) -> None:
            return None

        async def recv(self) -> str:
            raise websockets.exceptions.ConnectionClosed(
                websockets.frames.Close(code, reason), None
            )

        async def close(self) -> None:
            return None

    ws_client = UnraidWebSocketClient(
        "192.0.2.10",
        8043,
        api_token="uma_revoked_token_1234",
        on_auth_error=auth_errors.append,
        on_reconnect_failed=reconnect_failed,
        auto_reconnect=True,
        reconnect_delays=[1, 2, 5],
        max_retries=10,
    )

    connect_mock = MagicMock(return_value=_ClosingWS())
    with (
        patch("websockets.connect", connect_mock),
        patch("asyncio.sleep", new_callable=AsyncMock) as sleep_mock,
    ):
        await ws_client.start()

    assert connect_mock.call_count == 1
    sleep_mock.assert_not_awaited()
    assert len(auth_errors) == 1
    assert isinstance(auth_errors[0], UnraidAuthenticationError)
    reconnect_failed.assert_not_called()


async def test_ws_1008_unauthenticated_generic_reason_reconnects() -> None:
    """Unauthenticated 1008 with generic reason reconnects instead of killing WS push."""
    auth_errors: list[Exception] = []
    reconnect_failed = MagicMock()

    class _PolicyCloseWS:
        async def __aenter__(self) -> Self:
            return self

        async def __aexit__(self, *args: object) -> None:
            return None

        async def send(self, _data: str) -> None:
            return None

        async def recv(self) -> str:
            raise websockets.exceptions.ConnectionClosed(
                websockets.frames.Close(1008, "policy violation"), None
            )

        async def close(self) -> None:
            return None

    ws_client = UnraidWebSocketClient(
        "192.0.2.10",
        8043,
        api_token=None,
        on_auth_error=auth_errors.append,
        on_reconnect_failed=reconnect_failed,
        auto_reconnect=True,
        reconnect_delays=[1],
        max_retries=2,
    )

    connect_mock = MagicMock(return_value=_PolicyCloseWS())
    with (
        patch("websockets.connect", connect_mock),
        patch("asyncio.sleep", new_callable=AsyncMock) as sleep_mock,
    ):
        await ws_client.start()

    # Initial attempt + 2 reconnect retries (did NOT stop as an auth failure)
    assert connect_mock.call_count == 3
    assert sleep_mock.await_count == 2
    assert auth_errors == []
    reconnect_failed.assert_called_once()


@pytest.mark.parametrize(
    ("api_token", "reason"),
    [
        ("uma_revoked_token_1234", "policy violation"),
        ("uma_revoked_token_1234", ""),
        (None, "token revoked"),
    ],
)
async def test_ws_1008_authenticated_or_auth_reason_stops_immediately(
    api_token: str | None, reason: str
) -> None:
    """Close code 1008 stops immediately when authenticated or reason indicates auth."""
    auth_errors: list[Exception] = []
    reconnect_failed = MagicMock()

    class _PolicyCloseWS:
        async def __aenter__(self) -> Self:
            return self

        async def __aexit__(self, *args: object) -> None:
            return None

        async def send(self, _data: str) -> None:
            return None

        async def recv(self) -> str:
            raise websockets.exceptions.ConnectionClosed(
                websockets.frames.Close(1008, reason), None
            )

        async def close(self) -> None:
            return None

    ws_client = UnraidWebSocketClient(
        "192.0.2.10",
        8043,
        api_token=api_token,
        on_auth_error=auth_errors.append,
        on_reconnect_failed=reconnect_failed,
        auto_reconnect=True,
        reconnect_delays=[1, 2],
        max_retries=5,
    )

    connect_mock = MagicMock(return_value=_PolicyCloseWS())
    with (
        patch("websockets.connect", connect_mock),
        patch("asyncio.sleep", new_callable=AsyncMock) as sleep_mock,
    ):
        await ws_client.start()

    assert connect_mock.call_count == 1
    sleep_mock.assert_not_awaited()
    assert len(auth_errors) == 1
    assert isinstance(auth_errors[0], UnraidAuthenticationError)
    reconnect_failed.assert_not_called()


async def test_ws_abrupt_drop_then_401_on_reconnect_stops_immediately() -> None:
    """Upstream abrupt close followed by HTTP 401 on reconnect stops after 1 retry."""
    auth_errors: list[Exception] = []
    reconnect_failed = MagicMock()

    class _DroppingWS:
        async def __aenter__(self) -> Self:
            return self

        async def __aexit__(self, *args: object) -> None:
            return None

        async def send(self, _data: str) -> None:
            return None

        async def recv(self) -> str:
            raise websockets.exceptions.ConnectionClosed(None, None)

        async def close(self) -> None:
            return None

    ws_client = UnraidWebSocketClient(
        "192.0.2.10",
        8043,
        api_token="uma_revoked_token_1234",
        on_auth_error=auth_errors.append,
        on_reconnect_failed=reconnect_failed,
        auto_reconnect=True,
        reconnect_delays=[1, 2, 5],
        max_retries=10,
    )

    connect_mock = MagicMock(side_effect=[_DroppingWS(), _ws_401_error()])
    with (
        patch("websockets.connect", connect_mock),
        patch("asyncio.sleep", new_callable=AsyncMock) as sleep_mock,
    ):
        await ws_client.start()

    assert connect_mock.call_count == 2
    assert sleep_mock.await_count == 1
    assert len(auth_errors) == 1
    assert isinstance(auth_errors[0], UnraidAuthenticationError)
    reconnect_failed.assert_not_called()


async def test_ws_connect_401_raises_auth_error() -> None:
    """Direct connect() on HTTP 401 raises UnraidAuthenticationError."""
    auth_errors: list[Exception] = []
    ws_client = UnraidWebSocketClient(
        "192.0.2.10",
        8043,
        api_token="uma_revoked_token_1234",
        on_auth_error=auth_errors.append,
    )
    with (
        patch("websockets.connect", MagicMock(side_effect=_ws_401_error())),
        pytest.raises(UnraidAuthenticationError),
    ):
        await ws_client.connect()
    assert len(auth_errors) == 1


async def test_ws_auth_revocation_triggers_coordinator_reauth(
    hass: HomeAssistant,
    mock_async_unraid_client: MagicMock,
    mock_unraid_websocket_client_class: MagicMock,
) -> None:
    """WebSocket auth error triggers immediate coordinator auth check and HA reauth."""
    mock_async_unraid_client.get_auth_me = AsyncMock(
        return_value=AuthMeResponse(
            id="tok_1", name="ha", role="admin", domains=[], legacy=False
        )
    )
    entry = _scoped_entry(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED

    # Coordinator wires on_auth_error into UnraidWebSocketClient
    ws_kwargs = mock_unraid_websocket_client_class.call_args.kwargs
    assert "on_auth_error" in ws_kwargs
    on_auth_error = ws_kwargs["on_auth_error"]

    # Simulate token revocation on server
    mock_async_unraid_client.get_system_info.side_effect = UnraidAuthenticationError(
        "Unauthorized", status_code=401
    )
    on_auth_error(
        UnraidAuthenticationError(
            "WebSocket handshake rejected (HTTP 401)", status_code=401
        )
    )
    await hass.async_block_till_done()

    coordinator = entry.runtime_data.coordinator
    assert coordinator.last_update_success is False
    assert isinstance(coordinator.last_exception, ConfigEntryAuthFailed)
    flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert any(f["context"]["source"] == config_entries.SOURCE_REAUTH for f in flows)


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_auth_me_401_on_unauthenticated_vs_revoked_server(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """Initial /auth/me 401 after 200 telemetry treats server as unauthenticated; later 401 triggers reauth."""
    # Case 1: unauthenticated agent with leftover token in config entry
    mock_async_unraid_client.get_auth_me = AsyncMock(
        side_effect=UnraidAuthenticationError("Unauthorized", status_code=401)
    )
    unauth_entry = _scoped_entry(hass, entry_id="unauth_with_token")
    assert await hass.config_entries.async_setup(unauth_entry.entry_id)
    await hass.async_block_till_done()
    assert unauth_entry.state is ConfigEntryState.LOADED
    assert unauth_entry.runtime_data.coordinator.auth_me is None
    assert not hass.config_entries.flow.async_progress_by_handler(DOMAIN)

    # Case 2: previously authenticated token later revoked on /auth/me -> triggers reauth
    mock_async_unraid_client.get_auth_me = AsyncMock(
        return_value=AuthMeResponse(
            id="tok_1", name="ha", role="operator", domains=["docker"], legacy=False
        )
    )
    revoked_entry = _scoped_entry(hass, entry_id="revoked_later")
    assert await hass.config_entries.async_setup(revoked_entry.entry_id)
    await hass.async_block_till_done()
    assert revoked_entry.runtime_data.coordinator.auth_me is not None

    mock_async_unraid_client.get_auth_me = AsyncMock(
        side_effect=UnraidAuthenticationError("Unauthorized", status_code=401)
    )
    await revoked_entry.runtime_data.coordinator.async_refresh()
    await hass.async_block_till_done()
    assert isinstance(
        revoked_entry.runtime_data.coordinator.last_exception, ConfigEntryAuthFailed
    )
    flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert any(f["context"]["source"] == config_entries.SOURCE_REAUTH for f in flows)


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_container_update_403_raises_insufficient_permissions(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """Container update install returning 403 raises translated insufficient_permissions."""
    mock_async_unraid_client.get_auth_me = AsyncMock(
        return_value=AuthMeResponse(
            id="tok_op", name="vm-op", role="operator", domains=["vm"], legacy=False
        )
    )
    mock_async_unraid_client.check_all_container_updates = AsyncMock(
        return_value=ContainerUpdatesResult(
            containers=[
                ContainerUpdateInfo(
                    container_name="plex",
                    image="linuxserver/plex:latest",
                    current_digest="sha256:111111111111",
                    latest_digest="sha256:222222222222",
                    update_available=True,
                )
            ],
            total_count=1,
            updates_available=1,
        )
    )
    mock_async_unraid_client.update_container = AsyncMock(
        side_effect=UnraidForbiddenError("Forbidden", status_code=403)
    )

    entry = _scoped_entry(hass, options={CONF_ENABLE_CONTAINER_UPDATES: True})
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    update_entities = [
        s.entity_id for s in hass.states.async_all("update") if "plex" in s.entity_id
    ]
    assert update_entities
    with pytest.raises(HomeAssistantError) as err:
        await hass.services.async_call(
            "update",
            "install",
            {"entity_id": update_entities[0]},
            blocking=True,
        )
    assert err.value.translation_key == "insufficient_permissions"
    assert not hass.config_entries.flow.async_progress_by_handler(DOMAIN)


async def test_ws_start_auto_reconnect_false_raises_on_401() -> None:
    """When auto_reconnect is False, HTTP 401 raises UnraidAuthenticationError."""
    ws_client = UnraidWebSocketClient(
        "192.0.2.10",
        8043,
        api_token="uma_revoked_token_1234",
        auto_reconnect=False,
    )
    with (
        patch("websockets.connect", MagicMock(side_effect=_ws_401_error())),
        pytest.raises(UnraidAuthenticationError),
    ):
        await ws_client.start()


async def test_producer_contract_request_supports_kwargs_and_expected_json() -> None:
    """producer_contract.request passes optional kwargs and checks expected JSON payloads."""
    from tests.producer_contract import request

    with pytest.raises(UnraidForbiddenError, match="Forbidden"):
        await request(
            "auth-rbac-forbidden",
            "start_container",
            "abc123def456",
            kwargs={},
            expected_json=None,
        )
