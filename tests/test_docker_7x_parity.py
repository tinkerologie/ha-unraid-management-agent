"""Tests for Docker 7.x parity (#367): models, client, entities, services, diagnostics."""

from __future__ import annotations

from unittest.mock import AsyncMock

import pytest

from custom_components.unraid_management_agent.api.client import (
    _UPDATE_TIMEOUT,
    UnraidClient,
)
from custom_components.unraid_management_agent.api.exceptions import (
    UnraidValidationError,
)
from custom_components.unraid_management_agent.api.models import (
    ContainerHealthStatus,
    ContainerInfo,
    ContainerLogs,
    ContainerNetworkAttachResult,
    ContainerSizeInfo,
    ContainerTailscaleExitNodeStatus,
    ContainerTailscaleStatus,
    DockerAutostartAppliedEntry,
    DockerAutostartEntry,
    DockerAutostartOrderResult,
)


def test_container_info_auto_start_alias_and_legacy_compatibility() -> None:
    """ContainerInfo decodes both UMA 'auto_start' and legacy 'autostart' keys."""
    from_uma = ContainerInfo.model_validate(
        {
            "id": "abc123def456",
            "name": "plex",
            "state": "running",
            "auto_start": True,
            "auto_start_order": 2,
            "auto_start_wait": 15,
        }
    )
    assert from_uma.autostart is True
    assert from_uma.auto_start_order == 2
    assert from_uma.auto_start_wait == 15

    from_legacy = ContainerInfo.model_validate(
        {
            "id": "abc123def456",
            "name": "plex",
            "state": "running",
            "autostart": True,
        }
    )
    assert from_legacy.autostart is True

    constructed = ContainerInfo(id="abc123def456", name="plex", autostart=True)
    assert constructed.autostart is True


def test_container_info_tailscale_template_compose_and_health_models() -> None:
    """ContainerInfo decodes Tailscale, DockerMan/Compose, orphan, and health fields."""
    container = ContainerInfo.model_validate(
        {
            "id": "abc123def456",
            "name": "plex",
            "state": "running",
            "managed_by": "dockerman",
            "is_orphaned": False,
            "template_path": "/boot/config/plugins/dockerMan/templates-user/my-plex.xml",
            "web_ui_url": "http://192.168.1.100:32400/web",
            "support_url": "https://forums.unraid.net/topic/12345",
            "project_url": "https://www.plex.tv/",
            "registry_url": "https://hub.docker.com/r/plexinc/pms-docker",
            "shell": "bash",
            "compose_project": "media",
            "compose_service": "plex",
            "compose_working_dir": "/boot/config/plugins/compose.manager/projects/media",
            "compose_config_files": [
                "/boot/config/plugins/compose.manager/projects/media/docker-compose.yml"
            ],
            "tailscale_enabled": True,
            "tailscale": {
                "online": True,
                "version": "1.80.3",
                "hostname": "plex",
                "dns_name": "plex.tail12345.ts.net",
                "relay": "nyc",
                "tailscale_ips": ["100.64.0.10"],
                "primary_routes": ["192.168.1.0/24"],
                "is_exit_node": True,
                "exit_node_status": {
                    "id": "n123456CNTRL",
                    "online": True,
                    "tailscale_ips": ["100.64.0.1"],
                },
                "web_ui_url": "https://plex.tail12345.ts.net",
                "key_expiry": "2026-05-01T00:00:00Z",
                "key_expiry_days": 120,
                "key_expired": False,
                "backend_state": "Running",
                "needs_auth": False,
            },
            "health": {
                "status": "healthy",
                "failing_streak": 0,
                "last_check": "2026-01-01T00:00:00Z",
            },
        }
    )

    assert container.managed_by == "dockerman"
    assert container.is_orphaned is False
    assert (
        container.template_path
        == "/boot/config/plugins/dockerMan/templates-user/my-plex.xml"
    )
    assert container.web_ui_url == "http://192.168.1.100:32400/web"
    assert container.support_url == "https://forums.unraid.net/topic/12345"
    assert container.project_url == "https://www.plex.tv/"
    assert container.registry_url == "https://hub.docker.com/r/plexinc/pms-docker"
    assert container.shell == "bash"
    assert container.compose_project == "media"
    assert container.compose_service == "plex"
    assert (
        container.compose_working_dir
        == "/boot/config/plugins/compose.manager/projects/media"
    )
    assert container.compose_config_files == [
        "/boot/config/plugins/compose.manager/projects/media/docker-compose.yml"
    ]
    assert isinstance(container.tailscale, ContainerTailscaleStatus)
    assert isinstance(
        container.tailscale.exit_node_status, ContainerTailscaleExitNodeStatus
    )
    assert container.tailscale.primary_routes == ["192.168.1.0/24"]
    assert container.tailscale.exit_node_status.id == "n123456CNTRL"
    assert isinstance(container.health, ContainerHealthStatus)
    assert container.health.status == "healthy"
    assert container.health.failing_streak == 0


def test_container_size_logs_autostart_and_attach_models() -> None:
    """ContainerSizeInfo, ContainerLogs, autostart order, and network attach decode cleanly."""
    size = ContainerSizeInfo.model_validate(
        {
            "container_id": "abc123def456",
            "container_name": "plex",
            "size_rw_bytes": 100,
            "size_root_fs_bytes": 1000,
            "image_size_bytes": 500,
            "size_log_bytes": 450,
        }
    )
    assert size.size_log_bytes == 450

    logs = ContainerLogs.model_validate(
        {
            "container_id": "abc123def456",
            "container_name": "plex",
            "logs": "line1\nline2",
            "line_count": 2,
            "since": "2026-01-01T00:00:00Z",
            "until": "2026-01-01T01:00:00Z",
            "contains": "line",
            "next_cursor": "cur_123",
            "truncated": True,
        }
    )
    assert logs.until == "2026-01-01T01:00:00Z"
    assert logs.contains == "line"
    assert logs.next_cursor == "cur_123"
    assert logs.truncated is True

    entry = DockerAutostartEntry(id="plex", auto_start=True, wait_seconds=15)
    assert entry.model_dump(exclude_none=True) == {
        "id": "plex",
        "auto_start": True,
        "wait_seconds": 15,
    }

    order_result = DockerAutostartOrderResult.model_validate(
        {
            "containers": [
                {
                    "container_id": "abc123def456",
                    "container_name": "plex",
                    "auto_start": True,
                    "auto_start_order": 1,
                    "auto_start_wait": 15,
                }
            ],
            "removed": ["sonarr"],
            "enabled_count": 1,
            "file_removed": False,
            "message": "Updated Docker autostart order",
        }
    )
    assert isinstance(order_result.containers[0], DockerAutostartAppliedEntry)
    assert order_result.removed == ["sonarr"]

    attach = ContainerNetworkAttachResult.model_validate(
        {
            "container_id": "abc123def456",
            "container_name": "plex",
            "network_id": "net-1",
            "network_name": "media",
            "ip_address": "172.20.0.5",
            "gw_priority": -1,
            "preserved_networks": ["bridge"],
            "message": "Attached",
        }
    )
    assert attach.gw_priority == -1
    assert attach.preserved_networks == ["bridge"]


async def test_client_set_container_autostart_wait_seconds() -> None:
    """set_container_autostart sends strict UMA payload with optional wait_seconds."""
    client = UnraidClient("192.0.2.10")
    mock_request = AsyncMock(return_value={"success": True, "message": "ok"})
    client._request = mock_request  # type: ignore[method-assign]

    resp = await client.set_container_autostart("plex", enabled=True)
    assert resp.success is True
    mock_request.assert_awaited_once_with(
        "POST", "/docker/plex/autostart", json={"enabled": True}
    )

    mock_request.reset_mock()
    await client.set_container_autostart("plex", enabled=True, wait_seconds=15)
    mock_request.assert_awaited_once_with(
        "POST", "/docker/plex/autostart", json={"enabled": True, "wait_seconds": 15}
    )

    mock_request.reset_mock()
    await client.set_container_autostart("plex", enabled=True, wait_seconds=0)
    mock_request.assert_awaited_once_with(
        "POST", "/docker/plex/autostart", json={"enabled": True, "wait_seconds": 0}
    )

    with pytest.raises(UnraidValidationError):
        await client.set_container_autostart("plex", enabled=True, wait_seconds=-1)
    with pytest.raises(UnraidValidationError):
        await client.set_container_autostart("plex", enabled=True, wait_seconds=3601)


async def test_client_set_docker_autostart_order() -> None:
    """set_docker_autostart_order sends PUT /docker/autostart and unpacks data."""
    client = UnraidClient("192.0.2.10")
    mock_request = AsyncMock(
        return_value={
            "success": True,
            "message": "Updated Docker autostart order",
            "data": {
                "containers": [
                    {
                        "container_id": "abc123def456",
                        "container_name": "plex",
                        "auto_start": True,
                        "auto_start_order": 1,
                        "auto_start_wait": 15,
                    }
                ],
                "removed": ["sonarr"],
                "enabled_count": 1,
                "message": "Updated Docker autostart order",
            },
        }
    )
    client._request = mock_request  # type: ignore[method-assign]

    result = await client.set_docker_autostart_order(
        [
            DockerAutostartEntry(id="plex", auto_start=True, wait_seconds=15),
            {"id": "radarr", "auto_start": False},
        ]
    )
    assert result.enabled_count == 1
    assert result.removed == ["sonarr"]
    assert result.containers[0].container_name == "plex"
    mock_request.assert_awaited_once_with(
        "PUT",
        "/docker/autostart",
        json={
            "containers": [
                {"id": "plex", "auto_start": True, "wait_seconds": 15},
                {"id": "radarr", "auto_start": False},
            ]
        },
    )

    with pytest.raises(UnraidValidationError):
        await client.set_docker_autostart_order(
            [DockerAutostartEntry(id="plex", auto_start=True, wait_seconds=5000)]
        )


async def test_client_update_containers_selective_batch() -> None:
    """update_containers posts to /docker/update with validation and long timeout."""
    client = UnraidClient("192.0.2.10")
    mock_request = AsyncMock(
        return_value={
            "results": [
                {
                    "container_id": "abc123def456",
                    "container_name": "plex",
                    "updated": True,
                    "recreated": True,
                    "message": "Updated",
                }
            ],
            "succeeded": 1,
            "failed": 0,
            "skipped": 0,
        }
    )
    client._request = mock_request  # type: ignore[method-assign]

    result = await client.update_containers(["plex", "sonarr"], force=True)
    assert result.succeeded == 1
    assert result.results is not None
    assert result.results[0].container_name == "plex"
    mock_request.assert_awaited_once_with(
        "POST",
        "/docker/update",
        json={"containers": ["plex", "sonarr"], "force": True},
        timeout_seconds=_UPDATE_TIMEOUT,
    )

    mock_request.reset_mock()
    await client.update_containers(["plex"])
    mock_request.assert_awaited_once_with(
        "POST",
        "/docker/update",
        json={"containers": ["plex"]},
        timeout_seconds=_UPDATE_TIMEOUT,
    )

    with pytest.raises(UnraidValidationError):
        await client.update_containers([])
    with pytest.raises(UnraidValidationError):
        await client.update_containers([f"c{i}" for i in range(101)])


async def test_client_attach_container_network_and_windowed_logs() -> None:
    """attach_container_network and windowed get_container_logs send exact wire formats."""
    client = UnraidClient("192.0.2.10")
    mock_request = AsyncMock(
        return_value={
            "success": True,
            "message": "Attached",
            "data": {
                "container_id": "abc123def456",
                "container_name": "plex",
                "network_id": "net-1",
                "network_name": "media",
                "ip_address": "172.20.0.5",
                "gw_priority": -1,
                "message": "Attached",
            },
        }
    )
    client._request = mock_request  # type: ignore[method-assign]

    attach = await client.attach_container_network(
        "plex", "media", gw_priority=-1, confirm=True
    )
    assert attach.network_name == "media"
    assert attach.gw_priority == -1
    mock_request.assert_awaited_once_with(
        "POST",
        "/docker/plex/networks/attach",
        json={"network": "media", "confirm": True, "gw_priority": -1},
    )

    mock_request.reset_mock()
    mock_request.return_value = {
        "container_id": "abc123def456",
        "container_name": "plex",
        "logs": "err line",
        "line_count": 1,
        "until": "2026-01-01T01:00:00Z",
        "contains": "err",
        "next_cursor": "cursor-2",
        "truncated": True,
    }
    logs = await client.get_container_logs(
        "plex",
        since="2026-01-01T00:00:00Z",
        until="2026-01-01T01:00:00Z",
        contains="err",
        limit=50,
        cursor="cursor-1",
        timestamps=True,
    )
    assert logs.next_cursor == "cursor-2"
    assert logs.truncated is True
    mock_request.assert_awaited_once_with(
        "GET",
        "/docker/plex/logs",
        params={
            "since": "2026-01-01T00:00:00Z",
            "timestamps": True,
            "until": "2026-01-01T01:00:00Z",
            "contains": "err",
            "limit": 50,
            "cursor": "cursor-1",
        },
    )

    with pytest.raises(UnraidValidationError):
        await client.get_container_logs("plex", limit=0)

    # Reject path-traversal / reserved container_id values before making any HTTP call
    mock_request.reset_mock()
    for bad_id in ("../plugins/update-all#", "..", ".", "", "   ", "a/b", "a?x=1"):
        with pytest.raises(UnraidValidationError):
            await client.set_container_autostart(bad_id, enabled=True)
        with pytest.raises(UnraidValidationError):
            await client.attach_container_network(bad_id, "media")
        with pytest.raises(UnraidValidationError):
            await client.get_container_logs(bad_id)
    mock_request.assert_not_awaited()


@pytest.mark.usefixtures(
    "mock_unraid_client_class", "mock_unraid_websocket_client_class"
)
async def test_container_entities_autostart_alias_metadata_and_tailscale_attention(
    hass, mock_config_entry, mock_async_unraid_client
) -> None:
    """Entities decode auto_start, surface Docker 7.x metadata, and add 1 Tailscale sensor per TS container."""
    from homeassistant.helpers import entity_registry as er

    from custom_components.unraid_management_agent.cleanup import (
        _build_valid_dynamic_entity_keys,
        _container_switch_key,
    )

    mock_async_unraid_client.list_containers = AsyncMock(
        return_value=[
            ContainerInfo.model_validate(
                {
                    "id": "ts111",
                    "name": "plex",
                    "image": "plexinc/pms-docker:latest",
                    "state": "running",
                    "auto_start": True,
                    "auto_start_order": 1,
                    "auto_start_wait": 15,
                    "managed_by": "dockerman",
                    "is_orphaned": False,
                    "web_ui_url": "http://192.0.2.10:32400/web",
                    "compose_project": "media",
                    "compose_service": "plex",
                    "health": {
                        "status": "healthy",
                        "failing_streak": 0,
                        "last_check": "2026-01-01T00:00:00Z",
                    },
                    "tailscale_enabled": True,
                    "tailscale": {
                        "online": True,
                        "version": "1.80.3",
                        "hostname": "plex",
                        "dns_name": "plex.tail12345.ts.net",
                        "relay": "nyc",
                        "tailscale_ips": ["100.64.0.10"],
                        "is_exit_node": False,
                        "web_ui_url": "https://plex.tail12345.ts.net",
                        "key_expiry_days": 120,
                        "key_expired": False,
                        "backend_state": "Running",
                        "needs_auth": False,
                    },
                }
            ),
            ContainerInfo.model_validate(
                {
                    "id": "plain222",
                    "name": "sonarr",
                    "image": "lscr.io/linuxserver/sonarr:latest",
                    "state": "exited",
                    "auto_start": False,
                    "managed_by": "other",
                    "is_orphaned": True,
                    "tailscale_enabled": False,
                }
            ),
        ]
    )

    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    registry = er.async_get(hass)
    entries = er.async_entries_for_config_entry(registry, mock_config_entry.entry_id)
    plex_key = _container_switch_key("plex")
    sonarr_key = _container_switch_key("sonarr")

    # 1. Existing container switch unique IDs preserved & metadata attributes populated
    plex_switch_id = registry.async_get_entity_id(
        "switch", "unraid_management_agent", f"{mock_config_entry.entry_id}_{plex_key}"
    )
    assert plex_switch_id is not None
    plex_state = hass.states.get(plex_switch_id)
    assert plex_state is not None
    assert plex_state.state == "on"
    assert plex_state.attributes["managed_by"] == "dockerman"
    assert plex_state.attributes["is_orphaned"] is False
    assert plex_state.attributes["auto_start_order"] == 1
    assert plex_state.attributes["auto_start_wait"] == 15
    assert plex_state.attributes["web_ui_url"] == "http://192.0.2.10:32400/web"
    assert plex_state.attributes["compose_project"] == "media"
    assert plex_state.attributes["compose_service"] == "plex"
    assert plex_state.attributes["health"] == {
        "status": "healthy",
        "failing_streak": 0,
        "last_check": "2026-01-01T00:00:00Z",
    }
    assert plex_state.attributes["tailscale_enabled"] is True
    assert plex_state.attributes["tailscale_online"] is True
    assert plex_state.attributes["tailscale_dns_name"] == "plex.tail12345.ts.net"
    assert plex_state.attributes["tailscale_relay"] == "nyc"
    assert plex_state.attributes["tailscale_key_expiry_days"] == 120
    assert plex_state.attributes["tailscale_key_expired"] is False
    assert plex_state.attributes["tailscale_needs_auth"] is False
    assert plex_state.attributes["tailscale_is_exit_node"] is False
    assert plex_state.attributes["tailscale_backend_state"] == "Running"

    sonarr_switch_id = registry.async_get_entity_id(
        "switch",
        "unraid_management_agent",
        f"{mock_config_entry.entry_id}_{sonarr_key}",
    )
    assert sonarr_switch_id is not None
    sonarr_state = hass.states.get(sonarr_switch_id)
    assert sonarr_state is not None
    assert sonarr_state.attributes["managed_by"] == "other"
    assert sonarr_state.attributes["is_orphaned"] is True
    assert "tailscale_enabled" not in sonarr_state.attributes

    # 2. Autostart switch accurately reflects auto_start=True (enable disabled-by-default switch)
    autostart_entry = registry.async_get_entity_id(
        "switch",
        "unraid_management_agent",
        f"{mock_config_entry.entry_id}_{plex_key}_autostart",
    )
    assert autostart_entry is not None
    registry.async_update_entity(autostart_entry, disabled_by=None)
    await hass.config_entries.async_reload(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    autostart_state = hass.states.get(autostart_entry)
    assert autostart_state is not None
    assert autostart_state.state == "on"
    assert autostart_state.attributes["auto_start_order"] == 1
    assert autostart_state.attributes["auto_start_wait"] == 15

    # 3. ONLY ONE tailscale_attention binary sensor created (for plex, NOT for sonarr)
    ts_entries = [
        e
        for e in er.async_entries_for_config_entry(registry, mock_config_entry.entry_id)
        if e.domain == "binary_sensor" and "tailscale_attention" in e.unique_id
    ]
    assert len(ts_entries) == 1
    assert (
        ts_entries[0].unique_id
        == f"{mock_config_entry.entry_id}_{plex_key}_tailscale_attention"
    )
    ts_state = hass.states.get(ts_entries[0].entity_id)
    assert ts_state is not None
    assert ts_state.state == "off"
    assert ts_state.attributes["device_class"] == "problem"

    # Flip needs_auth=True -> problem ON; key_expired=True -> problem ON
    coordinator = mock_config_entry.runtime_data.coordinator
    coordinator.async_set_updated_data(
        coordinator.data.__class__(
            **{
                **coordinator.data.__dict__,
                "containers": [
                    ContainerInfo.model_validate(
                        {
                            "id": "ts111",
                            "name": "plex",
                            "state": "running",
                            "tailscale_enabled": True,
                            "tailscale": {
                                "online": False,
                                "backend_state": "NeedsLogin",
                                "needs_auth": True,
                                "key_expired": False,
                            },
                        }
                    ),
                    ContainerInfo.model_validate(
                        {
                            "id": "plain222",
                            "name": "sonarr",
                            "state": "running",
                            "tailscale_enabled": True,
                            "tailscale": {
                                "online": False,
                                "needs_auth": False,
                                "key_expired": True,
                            },
                        }
                    ),
                ],
            }
        )
    )
    await hass.async_block_till_done()

    assert hass.states.get(ts_entries[0].entity_id).state == "on"
    # Dynamic addition for sonarr once it enables Tailscale
    sonarr_ts_id = registry.async_get_entity_id(
        "binary_sensor",
        "unraid_management_agent",
        f"{mock_config_entry.entry_id}_{sonarr_key}_tailscale_attention",
    )
    assert sonarr_ts_id is not None
    assert hass.states.get(sonarr_ts_id).state == "on"

    # 4. Cleanup valid keys include tailscale_attention only when tailscale_enabled
    valid_keys = _build_valid_dynamic_entity_keys(coordinator.data)
    assert f"{plex_key}_tailscale_attention" in valid_keys
    assert f"{sonarr_key}_tailscale_attention" in valid_keys


@pytest.mark.usefixtures(
    "mock_unraid_client_class", "mock_unraid_websocket_client_class"
)
async def test_service_container_set_autostart_wait_seconds_and_containers_update(
    hass, mock_config_entry, mock_async_unraid_client
) -> None:
    """container_set_autostart accepts optional wait_seconds; containers_update updates selectively."""
    import probatio
    from homeassistant.exceptions import HomeAssistantError, ServiceValidationError

    from custom_components.unraid_management_agent.api.exceptions import (
        UnraidForbiddenError,
    )
    from custom_components.unraid_management_agent.api.models import (
        ContainerBulkUpdateResult,
        ContainerUpdateResult,
    )
    from custom_components.unraid_management_agent.const import CONF_READ_ONLY, DOMAIN

    mock_async_unraid_client.update_containers = AsyncMock(
        return_value=ContainerBulkUpdateResult(
            results=[
                ContainerUpdateResult(
                    container_id="abc123",
                    container_name="plex",
                    updated=True,
                    recreated=True,
                    message="Updated",
                )
            ],
            succeeded=1,
            failed=0,
            skipped=0,
        )
    )

    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    # 1. container_set_autostart with optional wait_seconds
    await hass.services.async_call(
        DOMAIN,
        "container_set_autostart",
        {"container_id": "plex", "enabled": True, "wait_seconds": 20},
        blocking=True,
    )
    mock_async_unraid_client.set_container_autostart.assert_awaited_once_with(
        "plex", enabled=True, wait_seconds=20
    )

    # Reject out-of-range wait_seconds via schema validation
    with pytest.raises((probatio.Error, ServiceValidationError, ValueError)):
        await hass.services.async_call(
            DOMAIN,
            "container_set_autostart",
            {"container_id": "plex", "enabled": True, "wait_seconds": 4000},
            blocking=True,
        )

    # 2. containers_update service with optional response data & refresh
    response = await hass.services.async_call(
        DOMAIN,
        "containers_update",
        {
            "config_entry_id": mock_config_entry.entry_id,
            "containers": ["plex", "sonarr"],
            "force": True,
        },
        blocking=True,
        return_response=True,
    )
    mock_async_unraid_client.update_containers.assert_awaited_once_with(
        ["plex", "sonarr"], force=True
    )
    assert response == {
        "succeeded": 1,
        "failed": 0,
        "skipped": 0,
        "results": [
            {
                "container_id": "abc123",
                "container_name": "plex",
                "updated": True,
                "recreated": True,
                "message": "Updated",
            }
        ],
    }

    # 3. 403 Forbidden raises translated insufficient_permissions error
    mock_async_unraid_client.update_containers = AsyncMock(
        side_effect=UnraidForbiddenError("Forbidden", status_code=403)
    )
    with pytest.raises(HomeAssistantError) as exc_info:
        await hass.services.async_call(
            DOMAIN,
            "containers_update",
            {"containers": ["plex"]},
            blocking=True,
        )
    assert exc_info.value.translation_key == "insufficient_permissions"

    # 4. Read-only mode rejects containers_update
    hass.config_entries.async_update_entry(
        mock_config_entry, options={**mock_config_entry.options, CONF_READ_ONLY: True}
    )
    await hass.async_block_till_done()
    with pytest.raises(ServiceValidationError) as ro_exc:
        await hass.services.async_call(
            DOMAIN,
            "containers_update",
            {"containers": ["plex"]},
            blocking=True,
        )
    assert ro_exc.value.translation_key == "read_only_mode"


@pytest.mark.usefixtures(
    "mock_unraid_client_class", "mock_unraid_websocket_client_class"
)
async def test_diagnostics_redacts_tailscale_sensitive_fields(
    hass, mock_config_entry, mock_async_unraid_client
) -> None:
    """Diagnostics redact tailscale_ips, dns_name, web_ui_url, and hostname."""
    from homeassistant.components.diagnostics import REDACTED

    from custom_components.unraid_management_agent.diagnostics import (
        async_get_config_entry_diagnostics,
    )

    mock_async_unraid_client.list_containers = AsyncMock(
        return_value=[
            ContainerInfo.model_validate(
                {
                    "id": "ts111",
                    "name": "plex",
                    "state": "running",
                    "web_ui_url": "http://192.168.1.100:32400/web",
                    "tailscale_enabled": True,
                    "tailscale": {
                        "online": True,
                        "version": "1.80.3",
                        "hostname": "secret-plex-host",
                        "dns_name": "plex.tail99999.ts.net",
                        "relay": "nyc",
                        "tailscale_ips": ["100.64.0.10", "fd7a:115c:a1e0::1"],
                        "is_exit_node": False,
                        "exit_node_status": {
                            "id": "n123456CNTRL",
                            "online": True,
                            "tailscale_ips": ["100.64.0.1"],
                        },
                        "web_ui_url": "https://plex.tail99999.ts.net",
                        "key_expiry_days": 90,
                        "key_expired": False,
                        "backend_state": "Running",
                        "needs_auth": False,
                    },
                }
            )
        ]
    )

    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    diag = await async_get_config_entry_diagnostics(hass, mock_config_entry)
    containers = diag["coordinator_data"]["containers"]
    assert len(containers) == 1
    container = containers[0]
    assert container["web_ui_url"] == REDACTED
    ts = container["tailscale"]
    assert ts["tailscale_ips"] == REDACTED
    assert ts["dns_name"] == REDACTED
    assert ts["web_ui_url"] == REDACTED
    assert ts["hostname"] == REDACTED
    assert ts["exit_node_status"]["tailscale_ips"] == REDACTED
    # Non-sensitive operational telemetry remains visible
    assert ts["online"] is True
    assert ts["relay"] == "nyc"
    assert ts["key_expiry_days"] == 90
    assert ts["backend_state"] == "Running"
    serialized = str(diag)
    assert "100.64.0.10" not in serialized
    assert "100.64.0.1" not in serialized
    assert "plex.tail99999.ts.net" not in serialized
    assert "secret-plex-host" not in serialized


@pytest.mark.usefixtures(
    "mock_unraid_client_class", "mock_unraid_websocket_client_class"
)
async def test_tailscale_attention_sensor_on_container_device_mode(
    hass, mock_config_entry, mock_async_unraid_client
) -> None:
    """When enable_container_devices is on, tailscale_attention attaches to the container child device."""
    from homeassistant.helpers import entity_registry as er

    from custom_components.unraid_management_agent.cleanup import _container_switch_key
    from custom_components.unraid_management_agent.const import (
        CONF_ENABLE_CONTAINER_DEVICES,
    )

    hass.config_entries.async_update_entry(
        mock_config_entry,
        options={**mock_config_entry.options, CONF_ENABLE_CONTAINER_DEVICES: True},
    )
    mock_async_unraid_client.list_containers = AsyncMock(
        return_value=[
            ContainerInfo.model_validate(
                {
                    "id": "ts111",
                    "name": "plex",
                    "state": "running",
                    "tailscale_enabled": True,
                    "tailscale": {
                        "online": True,
                        "relay": "nyc",
                        "needs_auth": False,
                        "key_expired": False,
                        "primary_routes": ["10.0.0.0/24"],
                    },
                }
            )
        ]
    )

    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    registry = er.async_get(hass)
    plex_key = _container_switch_key("plex")
    ts_entry = registry.async_get_entity_id(
        "binary_sensor",
        "unraid_management_agent",
        f"{mock_config_entry.entry_id}_{plex_key}_tailscale_attention",
    )
    assert ts_entry is not None
    reg_entry = registry.async_get(ts_entry)
    assert reg_entry is not None
    assert reg_entry.translation_key == "container_device_tailscale_attention"
    state = hass.states.get(ts_entry)
    assert state is not None
    assert state.state == "off"
    assert state.attributes["primary_routes"] == ["10.0.0.0/24"]

    # When tailscale_enabled turns False, sensor becomes unavailable
    coordinator = mock_config_entry.runtime_data.coordinator
    coordinator.async_set_updated_data(
        coordinator.data.__class__(
            **{
                **coordinator.data.__dict__,
                "containers": [
                    ContainerInfo.model_validate(
                        {
                            "id": "ts111",
                            "name": "plex",
                            "state": "running",
                            "tailscale_enabled": False,
                        }
                    )
                ],
            }
        )
    )
    await hass.async_block_till_done()
    assert hass.states.get(ts_entry).state == "unavailable"
