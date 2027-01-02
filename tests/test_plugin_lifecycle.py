"""Tests for async .plg plugin lifecycle client methods, events, and services (#370)."""

from __future__ import annotations

import asyncio
import json
from contextlib import asynccontextmanager
from typing import Any, cast
from unittest.mock import Mock

import aiohttp
import pytest
from aiohttp.helpers import TimerNoop
from multidict import CIMultiDict, CIMultiDictProxy
from yarl import URL

from custom_components.unraid_management_agent.api.client import UnraidClient
from custom_components.unraid_management_agent.api.constants import EventType
from custom_components.unraid_management_agent.api.events import (
    PluginOperationUpdateEvent,
    PluginUpdatesUpdateEvent,
    parse_event,
)
from custom_components.unraid_management_agent.api.exceptions import (
    UnraidAuthenticationError,
    UnraidConflictError,
    UnraidForbiddenError,
    UnraidNotFoundError,
    UnraidValidationError,
)


class _StubSession:
    """Minimal byte-backed aiohttp session for offline client tests."""

    closed = False

    def __init__(self, status: int, payload: dict[str, Any]) -> None:
        self.status = status
        self.payload = payload
        self.calls: list[tuple[str, str, Any]] = []

    @asynccontextmanager
    async def request(
        self,
        *,
        method: str,
        url: str,
        headers: dict[str, str],
        json: Any = None,
        **_: Any,
    ) -> Any:
        self.calls.append((method, url, json))
        request_url = URL(url)
        response = aiohttp.ClientResponse(
            method,
            request_url,
            writer=None,
            continue100=None,
            timer=TimerNoop(),
            request_info=aiohttp.RequestInfo(
                request_url, method, CIMultiDictProxy(CIMultiDict(headers)), request_url
            ),
            traces=[],
            loop=asyncio.get_running_loop(),
            session=Mock(),
            stream_writer=Mock(),
        )
        response.status = self.status
        response._headers = CIMultiDictProxy(
            CIMultiDict({"Content-Type": "application/json"})
        )
        response._body = _encode_json(self.payload)
        try:
            yield response
        finally:
            response.close()


def _encode_json(payload: dict[str, Any]) -> bytes:
    return json.dumps(payload).encode()


def _client(status: int, payload: dict[str, Any]) -> tuple[UnraidClient, _StubSession]:
    stub = _StubSession(status, payload)
    client = UnraidClient(
        "unraid.invalid",
        session=cast("aiohttp.ClientSession", stub),
        api_token="uma_test_token",  # noqa: S106 - synthetic offline credential
    )
    return client, stub


def _accepted_payload(action: str, target: str | None = None) -> dict[str, Any]:
    op: dict[str, Any] = {
        "id": "plgop_abcdef0123456789",
        "action": action,
        "status": "running",
        "output": [],
        "started_at": "2026-01-01T00:00:00Z",
        "updated_at": "2026-01-01T00:00:00Z",
    }
    if target is not None:
        op["target"] = target
    return {
        "success": True,
        "operation_id": "plgop_abcdef0123456789",
        "message": f"Plugin {action} started",
        "operation": op,
        "timestamp": "2026-01-01T00:00:00Z",
    }


async def test_client_update_plugin_202_and_force() -> None:
    """update_plugin posts to /plugins/{name}/update and parses 202 Accepted."""
    client, stub = _client(202, _accepted_payload("update", "community.applications"))
    result = await client.update_plugin("community.applications")
    assert result.started is True
    assert result.operation_id == "plgop_abcdef0123456789"
    assert result.operation is not None
    assert result.operation.action == "update"
    assert result.operation.target == "community.applications"
    assert stub.calls == [
        (
            "POST",
            "http://unraid.invalid:8043/api/v1/plugins/community.applications/update",
            None,
        )
    ]

    client_force, stub_force = _client(202, _accepted_payload("update", "sample"))
    await client_force.update_plugin("sample", force=True)
    assert stub_force.calls == [
        (
            "POST",
            "http://unraid.invalid:8043/api/v1/plugins/sample/update",
            {"force": True},
        )
    ]


async def test_client_update_all_plugins_202_and_200() -> None:
    """update_all_plugins handles both 202 Accepted (started) and 200 OK (up to date)."""
    client_started, stub_started = _client(202, _accepted_payload("update_all"))
    started = await client_started.update_all_plugins()
    assert started.started is True
    assert started.operation_id == "plgop_abcdef0123456789"
    assert stub_started.calls == [
        ("POST", "http://unraid.invalid:8043/api/v1/plugins/update-all", None)
    ]

    client_noop, _ = _client(
        200,
        {
            "success": True,
            "message": "No eligible plugin updates available (1 skipped)",
            "updated": 0,
            "skipped": 1,
            "results": [
                {
                    "name": "unraid-management-agent",
                    "status": "skipped",
                    "reason": "protected plugin",
                }
            ],
            "timestamp": "2026-01-01T00:00:00Z",
        },
    )
    noop = await client_noop.update_all_plugins()
    assert noop.started is False
    assert noop.operation_id is None
    assert noop.updated == 0
    assert noop.skipped == 1
    assert noop.results is not None
    assert noop.results[0].status == "skipped"


async def test_client_install_remove_and_operations() -> None:
    """install_plugin, remove_plugin, list/get/cancel operations map endpoints and DTOs."""
    client_install, stub_install = _client(202, _accepted_payload("install"))
    res_install = await client_install.install_plugin(
        "https://example.invalid/plugin.plg", forced=True
    )
    assert res_install.operation_id == "plgop_abcdef0123456789"
    assert stub_install.calls == [
        (
            "POST",
            "http://unraid.invalid:8043/api/v1/plugins/install",
            {"url": "https://example.invalid/plugin.plg", "forced": True},
        )
    ]

    client_remove, stub_remove = _client(202, _accepted_payload("remove", "sample"))
    res_remove = await client_remove.remove_plugin("sample")
    assert res_remove.operation_id == "plgop_abcdef0123456789"
    assert stub_remove.calls == [
        ("DELETE", "http://unraid.invalid:8043/api/v1/plugins/sample", None)
    ]

    op_body = _accepted_payload("update", "sample")["operation"]
    client_list, stub_list = _client(
        200,
        {
            "operations": [op_body],
            "total_count": 1,
            "timestamp": "2026-01-01T00:00:00Z",
        },
    )
    listed = await client_list.list_plugin_operations()
    assert listed.total_count == 1
    assert listed.operations[0].id == "plgop_abcdef0123456789"
    assert stub_list.calls == [
        ("GET", "http://unraid.invalid:8043/api/v1/plugins/operations", None)
    ]

    client_get, stub_get = _client(200, op_body)
    got = await client_get.get_plugin_operation("plgop_abcdef0123456789")
    assert got.id == "plgop_abcdef0123456789"
    assert stub_get.calls == [
        (
            "GET",
            "http://unraid.invalid:8043/api/v1/plugins/operations/plgop_abcdef0123456789",
            None,
        )
    ]

    cancelled_op = {**op_body, "status": "cancelled"}
    client_cancel, stub_cancel = _client(200, cancelled_op)
    cancelled = await client_cancel.cancel_plugin_operation("plgop_abcdef0123456789")
    assert cancelled.status == "cancelled"
    assert stub_cancel.calls == [
        (
            "POST",
            "http://unraid.invalid:8043/api/v1/plugins/operations/plgop_abcdef0123456789/cancel",
            None,
        )
    ]


@pytest.mark.parametrize(
    ("status", "code", "exc_type"),
    [
        (401, "credential_required", UnraidAuthenticationError),
        (403, "read_only", UnraidForbiddenError),
        (404, "plugin_not_found", UnraidNotFoundError),
        (409, "protected_plugin", UnraidConflictError),
    ],
)
async def test_client_plugin_lifecycle_error_mapping(
    status: int, code: str, exc_type: type[Exception]
) -> None:
    """Plugin lifecycle error responses preserve status code and structured error code."""
    client, _ = _client(
        status,
        {
            "success": False,
            "code": code,
            "message": f"error: {code}",
            "timestamp": "2026-01-01T00:00:00Z",
        },
    )
    with pytest.raises(exc_type) as err:
        await client.update_plugin("sample")
    assert err.value.status_code == status
    assert err.value.error_code == code


def test_parse_plugin_websocket_events() -> None:
    """WebSocket parser decodes plugin_operation_update and plugin_updates_update."""
    op_event = parse_event(
        {
            "event": "plugin_operation_update",
            "timestamp": "2026-01-01T00:00:00Z",
            "data": {
                "id": "plgop_1",
                "action": "update",
                "target": "sample",
                "status": "running",
                "output": ["downloading..."],
            },
        }
    )
    assert isinstance(op_event, PluginOperationUpdateEvent)
    assert op_event.event_type is EventType.PLUGIN_OPERATION_UPDATE
    assert op_event.data.id == "plgop_1"
    assert op_event.data.status == "running"

    updates_event = parse_event(
        {
            "event": "plugin_updates_update",
            "timestamp": "2026-01-01T00:00:00Z",
            "data": {
                "plugins": [
                    {
                        "name": "sample",
                        "version": "1.0",
                        "update_available": True,
                        "latest_version": "2.0",
                    }
                ],
                "total_count": 1,
                "updates_available": 1,
            },
        }
    )
    assert isinstance(updates_event, PluginUpdatesUpdateEvent)
    assert updates_event.event_type is EventType.PLUGIN_UPDATES_UPDATE
    assert updates_event.data.updates_available == 1
    assert updates_event.data.plugins is not None
    assert updates_event.data.plugins[0].latest_version == "2.0"


def test_subscription_topics_include_plugin_events() -> None:
    """WebSocket subscriptions always include plugin lifecycle and update topics."""
    from custom_components.unraid_management_agent.api.models import CollectorStatus
    from custom_components.unraid_management_agent.collection import subscription_topics
    from custom_components.unraid_management_agent.coordinator import UnraidData

    topics = subscription_topics(UnraidData(collectors=CollectorStatus()), {})
    assert topics is not None
    assert "plugin_operation_update" in topics
    assert "plugin_updates_update" in topics


def test_merge_plugin_updates_preserves_installed_plugins() -> None:
    """plugin_updates_update merges updates without dropping up-to-date plugins."""
    from unittest.mock import MagicMock

    from custom_components.unraid_management_agent.api.models import (
        PluginInfo,
        PluginList,
    )
    from custom_components.unraid_management_agent.telemetry import (
        EventOutcome,
        UnraidData,
        UnraidTelemetryReconciler,
    )

    reconciler = UnraidTelemetryReconciler(MagicMock())
    snapshot = UnraidData(
        plugins=PluginList(
            plugins=[
                PluginInfo(
                    name="community.applications",
                    version="2026.10.01",
                    update_available=True,
                    latest_version="2026.10.06",
                ),
                PluginInfo(
                    name="user.scripts",
                    version="2026.09.01",
                    update_available=False,
                ),
            ],
            total_plugins=2,
            plugins_with_updates=1,
        )
    )

    # Pending check (plugins: null) preserves existing plugin inventory
    pending = PluginUpdatesUpdateEvent(
        data=PluginList(plugins=None, total_plugins=0, plugins_with_updates=0)
    )
    assert reconciler.apply_event(snapshot, pending) is EventOutcome.APPLIED
    assert snapshot.plugins is not None
    assert len(snapshot.plugins.plugins or []) == 2

    # Post-update refresh with zero pending updates clears update_available
    # while preserving both installed plugins
    empty_updates = PluginUpdatesUpdateEvent(
        data=PluginList(plugins=[], total_plugins=0, plugins_with_updates=0)
    )
    assert reconciler.apply_event(snapshot, empty_updates) is EventOutcome.APPLIED
    assert snapshot.plugins is not None
    by_name = {p.name: p for p in snapshot.plugins.plugins or []}
    assert set(by_name) == {"community.applications", "user.scripts"}
    assert by_name["community.applications"].update_available is False
    assert by_name["user.scripts"].update_available is False
    assert snapshot.plugins.plugins_with_updates == 0

    # New update detected for user.scripts updates only that plugin
    new_update = PluginUpdatesUpdateEvent(
        data=PluginList(
            plugins=[
                PluginInfo(
                    name="user.scripts",
                    version="2026.09.01",
                    update_available=True,
                    latest_version="2026.11.01",
                    update_status="update_available",
                )
            ],
            total_plugins=1,
            plugins_with_updates=1,
        )
    )
    assert reconciler.apply_event(snapshot, new_update) is EventOutcome.APPLIED
    by_name = {p.name: p for p in snapshot.plugins.plugins or []}
    assert set(by_name) == {"community.applications", "user.scripts"}
    assert by_name["user.scripts"].update_available is True
    assert by_name["user.scripts"].latest_version == "2026.11.01"
    assert snapshot.plugins.plugins_with_updates == 1


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_coordinator_wait_for_plugin_operation_ws_and_poll(
    hass,
    mock_unraid_client_class,
    mock_async_unraid_client,
) -> None:
    """Coordinator awaits terminal plugin operation via WS, pre-cached WS, poll, or timeout."""
    from homeassistant.const import CONF_API_TOKEN
    from pytest_homeassistant.common import MockConfigEntry

    from custom_components.unraid_management_agent.api.models import (
        AuthMeResponse,
        PluginOperation,
    )
    from custom_components.unraid_management_agent.const import DOMAIN

    from .const import MOCK_CONFIG, MOCK_OPTIONS

    mock_async_unraid_client.get_auth_me.return_value = AuthMeResponse(
        role="admin", legacy=True
    )
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Unraid (unraid-test)",
        data={**MOCK_CONFIG, CONF_API_TOKEN: "uma_admin_token"},
        options=MOCK_OPTIONS,
        entry_id="test_entry_wait",
    )
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    coordinator = entry.runtime_data.coordinator
    assert coordinator.has_verified_admin_token is True

    # 1. Instant wakeup when WS event arrives during wait
    async def _push_ws() -> None:
        await asyncio.sleep(0.01)
        coordinator._handle_raw_message(
            {
                "event": "plugin_operation_update",
                "data": {
                    "id": "plgop_ws",
                    "action": "update",
                    "target": "sample",
                    "status": "succeeded",
                    "output": ["done"],
                },
            }
        )

    pusher = asyncio.create_task(_push_ws())
    op = await coordinator.async_wait_for_plugin_operation(
        "plgop_ws", timeout=1.0, poll_interval=0.5
    )
    await pusher
    assert op.status == "succeeded"

    # 2. Pre-cached terminal WS event resolves immediately
    coordinator._handle_raw_message(
        {
            "event": "plugin_operation_update",
            "data": {
                "id": "plgop_cached",
                "action": "update",
                "target": "sample",
                "status": "failed",
                "output": [],
                "error": "boom",
            },
        }
    )
    cached_op = await coordinator.async_wait_for_plugin_operation(
        "plgop_cached", timeout=1.0, poll_interval=0.5
    )
    assert cached_op.status == "failed"

    # 3. Polling fallback when no WS event arrives
    mock_async_unraid_client.get_plugin_operation.side_effect = [
        PluginOperation(id="plgop_poll", action="update", status="running"),
        PluginOperation(id="plgop_poll", action="update", status="succeeded"),
    ]
    polled_op = await coordinator.async_wait_for_plugin_operation(
        "plgop_poll", timeout=1.0, poll_interval=0.01
    )
    assert polled_op.status == "succeeded"
    assert mock_async_unraid_client.get_plugin_operation.await_count == 2

    # 4. Timeout when operation remains running
    mock_async_unraid_client.get_plugin_operation.side_effect = None
    mock_async_unraid_client.get_plugin_operation.return_value = PluginOperation(
        id="plgop_hang", action="update", status="running"
    )
    with pytest.raises(TimeoutError):
        await coordinator.async_wait_for_plugin_operation(
            "plgop_hang", timeout=0.05, poll_interval=0.01
        )


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_plugins_update_all_service_action_and_client_only_boundary(
    hass,
    mock_unraid_client_class,
    mock_async_unraid_client,
) -> None:
    """plugins_update_all returns optional response immediately; install/remove/cancel stay client-only."""
    from homeassistant.const import ATTR_CONFIG_ENTRY_ID, CONF_API_TOKEN
    from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
    from pytest_homeassistant.common import MockConfigEntry

    from custom_components.unraid_management_agent.api.models import (
        AuthMeResponse,
        PluginOperation,
        PluginOperationAccepted,
    )
    from custom_components.unraid_management_agent.const import CONF_READ_ONLY, DOMAIN

    from .const import MOCK_CONFIG, MOCK_OPTIONS

    mock_async_unraid_client.get_auth_me.return_value = AuthMeResponse(
        role="admin", legacy=False
    )
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Unraid (unraid-test)",
        data={**MOCK_CONFIG, CONF_API_TOKEN: "uma_admin_token"},
        options=MOCK_OPTIONS,
        entry_id="test_entry_svc",
    )
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    # Client-only lifecycle methods must NOT be registered as HA services
    assert hass.services.has_service(DOMAIN, "plugins_update_all")
    for forbidden_svc in (
        "install_plugin",
        "plugin_install",
        "remove_plugin",
        "plugin_remove",
        "cancel_plugin_operation",
        "plugin_operation_cancel",
    ):
        assert not hass.services.has_service(DOMAIN, forbidden_svc)

    # 202 Accepted -> returns status "started" immediately with operation_id & message
    mock_async_unraid_client.update_all_plugins.return_value = PluginOperationAccepted(
        success=True,
        operation_id="plgop_batch_1",
        message="Batch plugin update started",
        operation=PluginOperation(
            id="plgop_batch_1", action="update_all", status="running"
        ),
    )
    response = await hass.services.async_call(
        DOMAIN,
        "plugins_update_all",
        {ATTR_CONFIG_ENTRY_ID: entry.entry_id},
        blocking=True,
        return_response=True,
    )
    assert response == {
        "status": "started",
        "operation_id": "plgop_batch_1",
        "message": "Batch plugin update started",
    }

    # 200 OK -> returns status "up_to_date" with operation_id None
    mock_async_unraid_client.update_all_plugins.return_value = PluginOperationAccepted(
        success=True,
        operation_id=None,
        message="No eligible plugin updates available",
        updated=0,
        skipped=0,
        results=[],
    )
    noop_response = await hass.services.async_call(
        DOMAIN,
        "plugins_update_all",
        {ATTR_CONFIG_ENTRY_ID: entry.entry_id},
        blocking=True,
        return_response=True,
    )
    assert noop_response == {
        "status": "up_to_date",
        "operation_id": None,
        "message": "No eligible plugin updates available",
    }

    # Error mappings: 403, 409, 401
    mock_async_unraid_client.update_all_plugins.side_effect = UnraidForbiddenError(
        "denied", status_code=403
    )
    with pytest.raises(HomeAssistantError) as err_403:
        await hass.services.async_call(
            DOMAIN, "plugins_update_all", blocking=True, return_response=True
        )
    assert err_403.value.translation_key == "insufficient_permissions"

    mock_async_unraid_client.update_all_plugins.side_effect = UnraidConflictError(
        "busy", error_code="operation_in_progress", status_code=409
    )
    with pytest.raises(HomeAssistantError) as err_409:
        await hass.services.async_call(
            DOMAIN, "plugins_update_all", blocking=True, return_response=True
        )
    assert err_409.value.translation_key == "plugins_update_all_conflict"

    mock_async_unraid_client.update_all_plugins.side_effect = UnraidAuthenticationError(
        "auth required", status_code=401
    )
    with pytest.raises(HomeAssistantError) as err_401:
        await hass.services.async_call(
            DOMAIN, "plugins_update_all", blocking=True, return_response=True
        )
    assert err_401.value.translation_key == "plugins_update_all_auth_required"

    # Integration read-only mode refuses service call
    mock_async_unraid_client.update_all_plugins.side_effect = None
    hass.config_entries.async_update_entry(
        entry, options={**entry.options, CONF_READ_ONLY: True}
    )
    with pytest.raises(ServiceValidationError) as err_ro:
        await hass.services.async_call(
            DOMAIN, "plugins_update_all", blocking=True, return_response=True
        )
    assert err_ro.value.translation_key == "read_only_mode"


@pytest.mark.parametrize(
    "bad_segment",
    [
        "",
        "   ",
        ".",
        "..",
        "../plugins/update-all#",
        "foo/bar",
        "foo\\bar",
        "foo?bar=1",
        "foo#frag",
        "foo\nbar",
    ],
)
async def test_client_plugin_path_segments_reject_traversal(bad_segment: str) -> None:
    """Plugin path-interpolated methods reject traversal/reserved segments before HTTP."""
    client, stub = _client(200, {})

    with pytest.raises(UnraidValidationError):
        await client.update_plugin(bad_segment)
    with pytest.raises(UnraidValidationError):
        await client.remove_plugin(bad_segment)
    with pytest.raises(UnraidValidationError):
        await client.get_plugin_operation(bad_segment)
    with pytest.raises(UnraidValidationError):
        await client.cancel_plugin_operation(bad_segment)

    assert stub.calls == []


@pytest.mark.usefixtures("mock_unraid_websocket_client_class")
async def test_coordinator_plugin_waiter_hardening_and_stale_ws_regression(
    hass,
    mock_unraid_client_class,
    mock_async_unraid_client,
) -> None:
    """Waiters re-raise 401/403, cancel on stop, guard capacity, and reject stale WS updates."""
    from homeassistant.const import CONF_API_TOKEN
    from pytest_homeassistant.common import MockConfigEntry

    from custom_components.unraid_management_agent.api.models import (
        AuthMeResponse,
        PluginInfo,
        PluginList,
        PluginOperation,
    )
    from custom_components.unraid_management_agent.const import DOMAIN
    from custom_components.unraid_management_agent.coordinator import (
        _MAX_CACHED_PLUGIN_OPERATIONS,
    )
    from custom_components.unraid_management_agent.telemetry import (
        EventOutcome,
        UnraidData,
    )
    from custom_components.unraid_management_agent.telemetry.event_application import (
        apply_event,
    )
    from custom_components.unraid_management_agent.update import UnraidPluginUpdate

    from .const import MOCK_CONFIG, MOCK_OPTIONS

    mock_async_unraid_client.get_auth_me.return_value = AuthMeResponse(
        role="admin", legacy=False
    )
    mock_async_unraid_client.list_plugins.return_value = PluginList(
        plugins=[
            PluginInfo(
                name="sample",
                version="1.0.0",
                update_available=True,
                latest_version="2.0.0",
            )
        ],
        total_plugins=1,
        plugins_with_updates=1,
    )
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Unraid (unraid-test)",
        data={**MOCK_CONFIG, CONF_API_TOKEN: "uma_admin_token"},
        options=MOCK_OPTIONS,
        entry_id="test_entry_waiter_hardening",
    )
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    coordinator = entry.runtime_data.coordinator

    # (a) 401 and 403 are re-raised immediately during polling fallback
    for auth_exc in (
        UnraidAuthenticationError("Unauthorized", status_code=401),
        UnraidForbiddenError("Forbidden", status_code=403),
    ):
        mock_async_unraid_client.get_plugin_operation.reset_mock()
        mock_async_unraid_client.get_plugin_operation.side_effect = auth_exc
        with pytest.raises(type(auth_exc)):
            await coordinator.async_wait_for_plugin_operation(
                f"plgop_auth_{auth_exc.status_code}", timeout=5.0, poll_interval=0.01
            )
        assert mock_async_unraid_client.get_plugin_operation.await_count == 1

    # (b) Stopping WebSocket / unloading cancels pending waiters cleanly
    mock_async_unraid_client.get_plugin_operation.side_effect = None
    wait_task = asyncio.create_task(
        coordinator.async_wait_for_plugin_operation(
            "plgop_unload", timeout=30.0, poll_interval=10.0
        )
    )
    await asyncio.sleep(0.01)
    assert "plgop_unload" in coordinator._plugin_op_waiters
    await coordinator.async_stop_websocket()
    with pytest.raises(asyncio.CancelledError):
        await wait_task
    assert coordinator._plugin_op_waiters == {}

    # (c) Delayed "running" WS event after "succeeded" does NOT regress data or in_progress
    entity = UnraidPluginUpdate(coordinator, "sample")
    coordinator._handle_raw_message(
        {
            "event": "plugin_operation_update",
            "data": {
                "id": "plgop_race",
                "action": "update",
                "target": "sample",
                "status": "succeeded",
                "output": ["done"],
            },
        }
    )
    assert coordinator.data.plugin_operation is not None
    assert coordinator.data.plugin_operation.status == "succeeded"
    assert entity.in_progress is False

    coordinator._handle_raw_message(
        {
            "event": "plugin_operation_update",
            "data": {
                "id": "plgop_race",
                "action": "update",
                "target": "sample",
                "status": "running",
                "output": ["stale"],
            },
        }
    )
    assert coordinator.data.plugin_operation.status == "succeeded"
    assert entity.in_progress is False

    # Defense-in-depth: apply_event directly also ignores stale non-terminal event
    snapshot = UnraidData(
        plugin_operation=PluginOperation(
            id="plgop_direct", action="update", target="sample", status="succeeded"
        )
    )
    stale_event = PluginOperationUpdateEvent(
        data=PluginOperation(
            id="plgop_direct", action="update", target="sample", status="running"
        )
    )
    assert apply_event(snapshot, stale_event) is EventOutcome.IGNORED
    assert snapshot.plugin_operation is not None
    assert snapshot.plugin_operation.status == "succeeded"

    # (d) Updating an existing operation.id at capacity does not evict another key
    coordinator._plugin_operations.clear()
    for i in range(_MAX_CACHED_PLUGIN_OPERATIONS):
        assert coordinator.record_plugin_operation(
            PluginOperation(id=f"plgop_cap_{i}", action="update", status="running")
        )
    assert len(coordinator._plugin_operations) == _MAX_CACHED_PLUGIN_OPERATIONS
    assert "plgop_cap_0" in coordinator._plugin_operations

    # Updating existing key at capacity preserves plgop_cap_0
    assert coordinator.record_plugin_operation(
        PluginOperation(id="plgop_cap_25", action="update", status="succeeded")
    )
    assert len(coordinator._plugin_operations) == _MAX_CACHED_PLUGIN_OPERATIONS
    assert "plgop_cap_0" in coordinator._plugin_operations
    assert coordinator._plugin_operations["plgop_cap_25"].status == "succeeded"

    # Recording a brand-new key at capacity evicts the oldest key
    assert coordinator.record_plugin_operation(
        PluginOperation(id="plgop_cap_new", action="update", status="running")
    )
    assert len(coordinator._plugin_operations) == _MAX_CACHED_PLUGIN_OPERATIONS
    assert "plgop_cap_0" not in coordinator._plugin_operations
    assert "plgop_cap_new" in coordinator._plugin_operations
