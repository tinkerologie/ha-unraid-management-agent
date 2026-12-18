"""Test resource icons: entity pictures, the icon proxy view, and diagnostics."""

from __future__ import annotations

import asyncio
import json
import re
from datetime import timedelta
from http import HTTPStatus
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, MagicMock

import pytest
from aiohttp.test_utils import make_mocked_request
from freezegun.api import FrozenDateTimeFactory
from homeassistant.const import ATTR_ENTITY_PICTURE
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component
from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.unraid_management_agent.api import (
    ContainerInfo,
    ResourceIcon,
    UnraidAPIError,
    UnraidConnectionError,
    UnraidNotFoundError,
    VMInfo,
)
from custom_components.unraid_management_agent.api.models import (
    ContainerUpdateInfo,
    ContainerUpdatesResult,
)
from custom_components.unraid_management_agent.const import (
    CONF_ENABLE_CONTAINER_DEVICES,
    CONF_ENABLE_CONTAINER_UPDATES,
    CONF_ENABLE_VM_DEVICES,
    DOMAIN,
)
from custom_components.unraid_management_agent.diagnostics import (
    async_get_config_entry_diagnostics,
)
from custom_components.unraid_management_agent.resource_icon import (
    ICON_PROXY_URL,
    UnraidResourceIconView,
)
from custom_components.unraid_management_agent.switch import (
    _make_unique_key,
    _make_vm_unique_key,
)
from custom_components.unraid_management_agent.update import container_update_key

from .const import MOCK_CONFIG, MOCK_OPTIONS

ENTRY_ID = "test_entry_id"
PLEX_HASH = "0123456789abcdef"
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
SVG = b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>'
ICON_PATH = f"/api/unraid_management_agent/icon/{ENTRY_ID}/docker"
VM_ICON_PATH = f"/api/unraid_management_agent/icon/{ENTRY_ID}/vm"
WIN_ID = "0123456789abcdef0123456789abcdef"
WIN_HASH = "89abcdef01234567"

pytestmark = pytest.mark.usefixtures(
    "mock_unraid_client_class", "mock_unraid_websocket_client_class"
)


def _containers() -> list[ContainerInfo]:
    def container(name: str, **icon: Any) -> ContainerInfo:
        return ContainerInfo.model_validate(
            {"id": f"{name}_id", "name": name, "state": "running", **icon}
        )

    return [
        # Local icon preferred over its external URL
        container(
            "plex",
            has_local_icon=True,
            icon_hash=PLEX_HASH,
            icon_url="https://example.com/plex.png",
        ),
        container("my app", has_local_icon=True),
        container("sonarr", icon_url="https://example.com:8443/sonarr.png"),
        container("credentials", icon_url="https://user:pw@example.com/x.png"),
        container("ftp", icon_url="ftp://example.com/x.png"),
        container("script", icon_url="javascript:alert(1)"),
        container("no-host", icon_url="https:///x.png"),
        container("bad-port", icon_url="https://example.com:99999/x.png"),
        container("spaces", icon_url="https://example.com/a b.png"),
        container("none"),
    ]


async def _setup(
    hass: HomeAssistant,
    client: MagicMock,
    containers: list[Any] | None = None,
    vms: list[Any] | None = None,
    **options: Any,
) -> MockConfigEntry:
    assert await async_setup_component(hass, "http", {})
    client.list_containers.return_value = (
        _containers() if containers is None else containers
    )
    if vms is not None:
        client.list_vms.return_value = vms
    client.get_docker_icon = AsyncMock(
        return_value=ResourceIcon(content=PNG, content_type="image/png", etag=PLEX_HASH)
    )
    client.get_vm_icon = AsyncMock(
        return_value=ResourceIcon(content=PNG, content_type="image/png", etag=WIN_HASH)
    )
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Unraid (unraid-test)",
        data=MOCK_CONFIG,
        options={**MOCK_OPTIONS, **options},
        entry_id=ENTRY_ID,
    )
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def _picture(hass: HomeAssistant, platform: str, key: str) -> str | None:
    entity_id = er.async_get(hass).async_get_entity_id(
        platform, DOMAIN, f"{ENTRY_ID}_{key}"
    )
    assert entity_id is not None, key
    state = hass.states.get(entity_id)
    assert state is not None, entity_id
    return state.attributes.get(ATTR_ENTITY_PICTURE)


def _switch_key(name: str) -> str:
    return f"container_{_make_unique_key(name)}"


def _token(entry: MockConfigEntry) -> str:
    return entry.runtime_data.icon_token


async def _enable_autostart_switches(
    hass: HomeAssistant, entry: MockConfigEntry
) -> None:
    registry = er.async_get(hass)
    for registry_entry in er.async_entries_for_config_entry(registry, entry.entry_id):
        if registry_entry.unique_id.endswith("_autostart"):
            registry.async_update_entity(registry_entry.entity_id, disabled_by=None)
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()


@pytest.mark.parametrize("container_devices", [False, True])
async def test_container_entities_show_resource_icons(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock, container_devices: bool
) -> None:
    """Switches prefer the proxied local icon, then a valid external URL."""
    entry = await _setup(
        hass,
        mock_async_unraid_client,
        **{CONF_ENABLE_CONTAINER_DEVICES: container_devices},
    )
    await _enable_autostart_switches(hass, entry)
    token = _token(entry)

    for suffix in ("", "_autostart"):
        assert _picture(hass, "switch", _switch_key("plex") + suffix) == (
            f"{ICON_PATH}/plex?token={token}&v={PLEX_HASH}"
        )
        # No hash: no cache-busting parameter; the name is path-encoded
        assert _picture(hass, "switch", _switch_key("my app") + suffix) == (
            f"{ICON_PATH}/my%20app?token={token}"
        )
        assert (
            _picture(hass, "switch", _switch_key("sonarr") + suffix)
            == "https://example.com:8443/sonarr.png"
        )
        for name in (
            "credentials",
            "ftp",
            "script",
            "no-host",
            "bad-port",
            "spaces",
            "none",
        ):
            assert _picture(hass, "switch", _switch_key(name) + suffix) is None, name


async def test_entity_pictures_are_not_recorded(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """The tokenised picture URL is kept out of the recorder."""
    mock_async_unraid_client.check_all_container_updates.return_value = (
        ContainerUpdatesResult(containers=[ContainerUpdateInfo(container_name="plex")])
    )
    await _setup(
        hass, mock_async_unraid_client, **{CONF_ENABLE_CONTAINER_UPDATES: True}
    )
    registry = er.async_get(hass)
    for platform, key in (
        ("switch", _switch_key("plex")),
        ("update", container_update_key("plex")),
    ):
        entity_id = registry.async_get_entity_id(platform, DOMAIN, f"{ENTRY_ID}_{key}")
        state = hass.states.get(entity_id)
        assert ATTR_ENTITY_PICTURE in state.state_info["unrecorded_attributes"]


async def test_older_agents_leave_entity_pictures_unset(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """Agents without icon fields keep the MDI icons."""
    containers = [
        ContainerInfo.model_validate(
            {"id": "plex_id", "name": "plex", "state": "running"}
        ),
    ]
    await _setup(hass, mock_async_unraid_client, containers)

    assert _picture(hass, "switch", _switch_key("plex")) is None


async def test_removed_container_loses_entity_picture(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """A container that disappears from the agent drops its picture."""
    entry = await _setup(hass, mock_async_unraid_client)
    coordinator = entry.runtime_data.coordinator
    coordinator.async_set_updated_data(
        type(coordinator.data)(**{**coordinator.data.__dict__, "containers": []})
    )
    await hass.async_block_till_done()

    assert _picture(hass, "switch", _switch_key("plex")) is None


async def test_only_primary_container_entities_get_pictures(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """Action buttons and telemetry sensors keep their semantic icons."""
    mock_async_unraid_client.check_all_container_updates.return_value = (
        ContainerUpdatesResult(containers=[])
    )
    entry = await _setup(
        hass,
        mock_async_unraid_client,
        **{CONF_ENABLE_CONTAINER_UPDATES: True, CONF_ENABLE_CONTAINER_DEVICES: True},
    )
    registry = er.async_get(hass)
    # Enable everything, including disabled-by-default buttons and sensors
    for registry_entry in er.async_entries_for_config_entry(registry, entry.entry_id):
        if registry_entry.disabled_by is not None:
            registry.async_update_entity(registry_entry.entity_id, disabled_by=None)
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()

    plex_key = _make_unique_key("plex")
    plex_entities = set()
    pictured = set()
    for registry_entry in er.async_entries_for_config_entry(registry, entry.entry_id):
        if "plex" not in registry_entry.unique_id:
            continue
        plex_entities.add((registry_entry.domain, registry_entry.unique_id))
        state = hass.states.get(registry_entry.entity_id)
        assert state is not None, registry_entry.entity_id
        if ATTR_ENTITY_PICTURE in state.attributes:
            pictured.add(registry_entry.unique_id)

    assert pictured == {
        f"{ENTRY_ID}_container_{plex_key}",
        f"{ENTRY_ID}_container_{plex_key}_autostart",
        f"{ENTRY_ID}_{container_update_key('plex')}",
    }
    # The restart button and telemetry sensors exist but keep their MDI icons
    assert ("button", f"{ENTRY_ID}_container_plex_restart") in plex_entities
    assert any(domain == "sensor" for domain, _ in plex_entities)


@pytest.mark.parametrize("container_devices", [False, True])
async def test_container_update_entity_picture(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock, container_devices: bool
) -> None:
    """Update entities show the resource icon, else the brand icon as before."""
    mock_async_unraid_client.check_all_container_updates.return_value = (
        ContainerUpdatesResult(
            containers=[
                ContainerUpdateInfo(container_name=name, update_available=False)
                for name in ("plex", "sonarr", "none")
            ]
        )
    )
    entry = await _setup(
        hass,
        mock_async_unraid_client,
        **{
            CONF_ENABLE_CONTAINER_UPDATES: True,
            CONF_ENABLE_CONTAINER_DEVICES: container_devices,
        },
    )

    assert _picture(hass, "update", container_update_key("plex")) == (
        f"{ICON_PATH}/plex?token={_token(entry)}&v={PLEX_HASH}"
    )
    assert (
        _picture(hass, "update", container_update_key("sonarr"))
        == "https://example.com:8443/sonarr.png"
    )
    assert _picture(hass, "update", container_update_key("none")) == (
        f"/api/brands/integration/{DOMAIN}/icon.png"
    )


async def test_icon_proxy_serves_local_icon(
    hass: HomeAssistant,
    hass_client_no_auth: ClientSessionGenerator,
    mock_async_unraid_client: MagicMock,
) -> None:
    """The proxy streams validated raster bytes with hardened headers."""
    entry = await _setup(hass, mock_async_unraid_client)
    client = await hass_client_no_auth()

    response = await client.get(
        f"{ICON_PATH}/plex", params={"token": _token(entry), "v": PLEX_HASH}
    )

    assert response.status == HTTPStatus.OK
    assert await response.read() == PNG
    assert response.headers["Content-Type"] == "image/png"
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["Cross-Origin-Resource-Policy"] == "same-origin"
    assert response.headers["ETag"] == f'"{PLEX_HASH}"'
    # The URL changes with the hash, so this response never changes
    assert response.headers["Cache-Control"] == "private, max-age=31536000, immutable"
    mock_async_unraid_client.get_docker_icon.assert_awaited_once_with("plex", etag=None)


async def test_icon_proxy_revalidates_without_matching_version(
    hass: HomeAssistant,
    hass_client_no_auth: ClientSessionGenerator,
    mock_async_unraid_client: MagicMock,
) -> None:
    """Without the current hash in the URL browsers must revalidate."""
    entry = await _setup(hass, mock_async_unraid_client)
    client = await hass_client_no_auth()

    response = await client.get(
        f"{ICON_PATH}/plex", params={"token": _token(entry), "v": "stale"}
    )
    assert response.status == HTTPStatus.OK
    assert response.headers["Cache-Control"] == "private, no-cache"

    # A browser holding the current copy gets 304 from the proxy cache
    response = await client.get(
        f"{ICON_PATH}/plex",
        params={"token": _token(entry)},
        headers={"If-None-Match": f'"{PLEX_HASH}"'},
    )
    assert response.status == HTTPStatus.NOT_MODIFIED
    assert await response.read() == b""
    assert response.headers["ETag"] == f'"{PLEX_HASH}"'
    assert response.headers["Cross-Origin-Resource-Policy"] == "same-origin"
    assert mock_async_unraid_client.get_docker_icon.await_count == 1

    # A different copy in the browser gets the current bytes
    response = await client.get(
        f"{ICON_PATH}/plex",
        params={"token": _token(entry)},
        headers={"If-None-Match": '"0000000000000000", W/"1111111111111111"'},
    )
    assert response.status == HTTPStatus.OK
    assert await response.read() == PNG


async def test_icon_proxy_caches_and_revalidates_upstream(
    hass: HomeAssistant,
    hass_client_no_auth: ClientSessionGenerator,
    mock_async_unraid_client: MagicMock,
    freezer: FrozenDateTimeFactory,
) -> None:
    """Repeat views use the cache; expired entries revalidate with the ETag."""
    entry = await _setup(hass, mock_async_unraid_client)
    client = await hass_client_no_auth()
    url = f"{ICON_PATH}/plex"
    params = {"token": _token(entry), "v": PLEX_HASH}
    fetch = mock_async_unraid_client.get_docker_icon

    for _ in range(3):
        response = await client.get(url, params=params)
        assert response.status == HTTPStatus.OK
    assert fetch.await_count == 1

    # Past the TTL: a 304 from the agent refreshes the cached copy
    freezer.tick(timedelta(hours=2))
    fetch.return_value = None
    response = await client.get(url, params=params)
    assert response.status == HTTPStatus.OK
    assert await response.read() == PNG
    fetch.assert_awaited_with("plex", etag=PLEX_HASH)
    assert fetch.await_count == 2

    response = await client.get(url, params=params)
    assert fetch.await_count == 2


async def test_icon_proxy_refetches_when_hash_changes(
    hass: HomeAssistant,
    hass_client_no_auth: ClientSessionGenerator,
    mock_async_unraid_client: MagicMock,
) -> None:
    """A new icon hash replaces the cached icon."""
    entry = await _setup(hass, mock_async_unraid_client)
    client = await hass_client_no_auth()
    token = _token(entry)
    await client.get(f"{ICON_PATH}/plex", params={"token": token})

    coordinator = entry.runtime_data.coordinator
    new_hash = "fedcba9876543210"
    containers = [
        c.model_copy(update={"icon_hash": new_hash}) if c.name == "plex" else c
        for c in coordinator.data.containers
    ]
    coordinator.async_set_updated_data(
        type(coordinator.data)(
            **{**coordinator.data.__dict__, "containers": containers}
        )
    )
    mock_async_unraid_client.get_docker_icon.return_value = ResourceIcon(
        content=PNG + b"new", content_type="image/png", etag=new_hash
    )

    response = await client.get(f"{ICON_PATH}/plex", params={"token": token})
    assert await response.read() == PNG + b"new"
    assert response.headers["ETag"] == f'"{new_hash}"'
    assert mock_async_unraid_client.get_docker_icon.await_count == 2


async def test_icon_proxy_forwards_browser_etag_on_cache_miss(
    hass: HomeAssistant,
    hass_client_no_auth: ClientSessionGenerator,
    mock_async_unraid_client: MagicMock,
) -> None:
    """With nothing cached, the browser's ETag is checked by the agent."""
    entry = await _setup(hass, mock_async_unraid_client)
    mock_async_unraid_client.get_docker_icon.return_value = None
    client = await hass_client_no_auth()

    response = await client.get(
        f"{ICON_PATH}/plex",
        params={"token": _token(entry)},
        headers={"If-None-Match": f'W/"{PLEX_HASH}"'},
    )

    assert response.status == HTTPStatus.NOT_MODIFIED
    mock_async_unraid_client.get_docker_icon.assert_awaited_once_with(
        "plex", etag=PLEX_HASH
    )


async def test_icon_proxy_rejects_bad_tokens(
    hass: HomeAssistant,
    hass_client_no_auth: ClientSessionGenerator,
    mock_async_unraid_client: MagicMock,
) -> None:
    """Missing, wrong, rotated and foreign-entry tokens are all 401."""
    entry = await _setup(hass, mock_async_unraid_client)
    client = await hass_client_no_auth()
    old_token = _token(entry)

    for params in ({}, {"token": "wrong"}, {"token": "ünïcode"}):
        response = await client.get(f"{ICON_PATH}/plex", params=params)
        assert response.status == HTTPStatus.UNAUTHORIZED
        assert response.headers["Cache-Control"] == "no-store"

    response = await client.get(
        "/api/unraid_management_agent/icon/other_entry/docker/plex",
        params={"token": old_token},
    )
    assert response.status == HTTPStatus.UNAUTHORIZED

    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert _token(entry) != old_token
    response = await client.get(f"{ICON_PATH}/plex", params={"token": old_token})
    assert response.status == HTTPStatus.UNAUTHORIZED

    # Unloaded entries reject every token
    new_token = _token(entry)
    await hass.config_entries.async_unload(entry.entry_id)
    response = await client.get(f"{ICON_PATH}/plex", params={"token": new_token})
    assert response.status == HTTPStatus.UNAUTHORIZED
    mock_async_unraid_client.get_docker_icon.assert_not_awaited()


async def test_icon_proxy_unauthorized_does_not_ban(
    hass: HomeAssistant,
    hass_client_no_auth: ClientSessionGenerator,
    mock_async_unraid_client: MagicMock,
) -> None:
    """A stale tokenised URL is not counted as a failed login."""
    await _setup(hass, mock_async_unraid_client)
    client = await hass_client_no_auth()

    response = await client.get(f"{ICON_PATH}/plex", params={"token": "stale"})

    assert response.status == HTTPStatus.UNAUTHORIZED
    assert not hass.data.get("http.ban.failed_login_attempts")


@pytest.mark.parametrize(
    ("path", "reason"),
    [
        ("docker/missing", "unknown container"),
        ("docker/sonarr", "external icon only"),
        ("docker/none", "no icon"),
        ("plugin/plex", "unsupported kind"),
        ("docker/" + "x" * 256, "oversized identifier"),
    ],
)
async def test_icon_proxy_not_found(
    hass: HomeAssistant,
    hass_client_no_auth: ClientSessionGenerator,
    mock_async_unraid_client: MagicMock,
    path: str,
    reason: str,
) -> None:
    """Only known resources with a local icon reach the agent."""
    entry = await _setup(hass, mock_async_unraid_client)
    client = await hass_client_no_auth()

    response = await client.get(
        f"/api/unraid_management_agent/icon/{ENTRY_ID}/{path}",
        params={"token": _token(entry)},
    )

    assert response.status == HTTPStatus.NOT_FOUND, reason
    mock_async_unraid_client.get_docker_icon.assert_not_awaited()


@pytest.mark.parametrize(
    ("result", "status"),
    [
        (UnraidNotFoundError("Icon not found", status_code=404), HTTPStatus.NOT_FOUND),
        (
            UnraidAPIError("bad", error_code="INVALID_ICON"),
            HTTPStatus.BAD_GATEWAY,
        ),
        (UnraidConnectionError("down"), HTTPStatus.BAD_GATEWAY),
        (
            ResourceIcon(content=SVG, content_type="image/svg+xml"),
            HTTPStatus.BAD_GATEWAY,
        ),
        (
            ResourceIcon(content=SVG, content_type="image/png"),
            HTTPStatus.BAD_GATEWAY,
        ),
        (
            ResourceIcon(
                content=PNG + b"\x00" * (2 * 1024 * 1024), content_type="image/png"
            ),
            HTTPStatus.BAD_GATEWAY,
        ),
    ],
    ids=["agent-404", "invalid-icon", "unreachable", "svg", "svg-as-png", "oversized"],
)
async def test_icon_proxy_upstream_failures(
    hass: HomeAssistant,
    hass_client_no_auth: ClientSessionGenerator,
    mock_async_unraid_client: MagicMock,
    result: Any,
    status: HTTPStatus,
) -> None:
    """Agent errors and unsafe payloads never reach the browser."""
    entry = await _setup(hass, mock_async_unraid_client)
    if isinstance(result, Exception):
        mock_async_unraid_client.get_docker_icon.side_effect = result
    else:
        mock_async_unraid_client.get_docker_icon.return_value = result
    client = await hass_client_no_auth()

    response = await client.get(f"{ICON_PATH}/plex", params={"token": _token(entry)})

    assert response.status == status
    body = await response.read()
    assert b"<svg" not in body
    assert response.headers["Cache-Control"] == "no-store"


async def test_icon_proxy_ignores_malformed_upstream_etag(
    hass: HomeAssistant,
    hass_client_no_auth: ClientSessionGenerator,
    mock_async_unraid_client: MagicMock,
) -> None:
    """A malformed ETag from any icon source is never echoed to browsers."""
    entry = await _setup(hass, mock_async_unraid_client)
    mock_async_unraid_client.get_docker_icon.return_value = ResourceIcon(
        content=PNG, content_type="image/png", etag='bad"\r\nX-Evil: 1'
    )
    client = await hass_client_no_auth()

    response = await client.get(f"{ICON_PATH}/plex", params={"token": _token(entry)})

    assert response.status == HTTPStatus.OK
    assert response.headers["ETag"] == f'"{PLEX_HASH}"'
    assert "X-Evil" not in response.headers


def _blocking_fetch(client: MagicMock) -> asyncio.Event:
    """Make the Docker icon fetch wait until the returned event is set."""
    release = asyncio.Event()
    icon = ResourceIcon(content=PNG, content_type="image/png", etag=PLEX_HASH)

    async def fetch(*_args: Any, **_kwargs: Any) -> ResourceIcon:
        await release.wait()
        return icon

    client.get_docker_icon = AsyncMock(side_effect=fetch)
    return release


async def test_icon_proxy_coalesces_concurrent_cold_requests(
    hass: HomeAssistant,
    hass_client_no_auth: ClientSessionGenerator,
    mock_async_unraid_client: MagicMock,
) -> None:
    """Concurrent requests for an uncached icon share one agent fetch."""
    entry = await _setup(hass, mock_async_unraid_client)
    release = _blocking_fetch(mock_async_unraid_client)
    client = await hass_client_no_auth()
    params = {"token": _token(entry), "v": PLEX_HASH}

    requests = [
        asyncio.ensure_future(client.get(f"{ICON_PATH}/plex", params=params))
        for _ in range(5)
    ]
    await asyncio.sleep(0.05)
    release.set()
    responses = await asyncio.gather(*requests)

    for response in responses:
        assert response.status == HTTPStatus.OK
        assert await response.read() == PNG
    assert mock_async_unraid_client.get_docker_icon.await_count == 1


async def test_icon_proxy_shared_fetch_survives_cancelled_request(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """A request that goes away does not cancel the fetch others wait on."""
    entry = await _setup(hass, mock_async_unraid_client)
    release = _blocking_fetch(mock_async_unraid_client)
    view = UnraidResourceIconView(hass)

    def request() -> Any:
        return make_mocked_request(
            "GET", f"{ICON_PATH}/plex?token={_token(entry)}&v={PLEX_HASH}"
        )

    first = asyncio.ensure_future(view.get(request(), ENTRY_ID, "docker", "plex"))
    second = asyncio.ensure_future(view.get(request(), ENTRY_ID, "docker", "plex"))
    await asyncio.sleep(0)
    first.cancel()
    await asyncio.sleep(0)
    release.set()

    response = await second
    assert first.cancelled()
    assert response.status == HTTPStatus.OK
    assert response.body == PNG
    assert mock_async_unraid_client.get_docker_icon.await_count == 1


async def test_icon_proxy_unload_cancels_in_flight_fetch(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """Unloading the entry cancels its icon fetches; waiters get a 502."""
    entry = await _setup(hass, mock_async_unraid_client)
    _blocking_fetch(mock_async_unraid_client)
    view = UnraidResourceIconView(hass)
    pending = asyncio.ensure_future(
        view.get(
            make_mocked_request(
                "GET", f"{ICON_PATH}/plex?token={_token(entry)}&v={PLEX_HASH}"
            ),
            ENTRY_ID,
            "docker",
            "plex",
        )
    )
    await asyncio.sleep(0)

    assert await hass.config_entries.async_unload(entry.entry_id)

    response = await asyncio.wait_for(pending, timeout=5)
    assert response.status == HTTPStatus.BAD_GATEWAY
    assert response.headers["Cache-Control"] == "no-store"


async def test_icon_cache_is_bounded(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """The cache drops least recently used icons past its size bounds."""
    entry = await _setup(hass, mock_async_unraid_client)
    cache = entry.runtime_data.icon_cache
    icon = ResourceIcon(content=PNG, content_type="image/png", etag=None)

    for index in range(cache.max_entries + 5):
        cache.put("docker", f"c{index}", None, icon)
    assert len(cache) == cache.max_entries
    assert cache.get("docker", "c0", None) is None

    big = ResourceIcon(
        content=b"\x00" * (cache.max_bytes // 2 + 1), content_type="image/png"
    )
    cache.put("docker", "big1", None, big)
    cache.put("docker", "big2", None, big)
    assert cache.get("docker", "big1", None) is None
    assert cache.get("docker", "big2", None) is not None
    assert cache.total_bytes <= cache.max_bytes

    huge = ResourceIcon(content=b"\x00" * (cache.max_bytes + 1), content_type="x")
    cache.put("docker", "big2", None, huge)
    assert cache.get("docker", "big2", None) is None

    await hass.config_entries.async_unload(entry.entry_id)
    assert len(cache) == 0


async def test_diagnostics_redact_icon_url_and_token(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """Diagnostics never contain icon URLs or the proxy token."""
    entry = await _setup(hass, mock_async_unraid_client)

    diagnostics = await async_get_config_entry_diagnostics(hass, entry)

    dumped = json.dumps(diagnostics, default=str)
    assert "example.com" not in dumped
    assert _token(entry) not in dumped
    plex = next(
        c for c in diagnostics["coordinator_data"]["containers"] if c["name"] == "plex"
    )
    assert plex["icon_url"] == "**REDACTED**"
    assert plex["icon_hash"] == PLEX_HASH


# Virtual machines -------------------------------------------------------------


def _vm(vm_id: str | None, name: str, **icon: Any) -> VMInfo:
    return VMInfo.model_validate(
        {"id": vm_id, "name": name, "state": "running", **icon}
    )


def _vm_id(index: int) -> str:
    return f"{index:032x}"


def _vms() -> list[VMInfo]:
    return [
        # Local icon preferred over its external URL
        _vm(
            WIN_ID,
            "Windows 11",
            has_local_icon=True,
            icon_hash=WIN_HASH,
            icon_url="https://example.com/win.png",
        ),
        _vm(_vm_id(2), "Ubuntu Server", has_local_icon=True),
        _vm(_vm_id(3), "External", icon_url="https://example.com/vm.png"),
        _vm(_vm_id(4), "Unsafe", icon_url="javascript:alert(1)"),
        # Older agents omit every icon field
        _vm(_vm_id(5), "Legacy"),
        # No libvirt UUID: the name is the only reference the agent accepts
        _vm(None, "No ID VM", has_local_icon=True),
    ]


def _vm_switch_key(vm_id: str | None, name: str) -> str:
    return f"vm_{_make_vm_unique_key(vm_id or name, name)}"


@pytest.mark.parametrize("vm_devices", [False, True])
async def test_vm_switch_shows_resource_icon(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock, vm_devices: bool
) -> None:
    """VM switches use the proxied local icon, keyed by the stable VM ID."""
    entry = await _setup(
        hass,
        mock_async_unraid_client,
        vms=_vms(),
        **{CONF_ENABLE_VM_DEVICES: vm_devices},
    )
    token = _token(entry)

    assert _picture(hass, "switch", _vm_switch_key(WIN_ID, "Windows 11")) == (
        f"{VM_ICON_PATH}/{WIN_ID}?token={token}&v={WIN_HASH}"
    )
    assert _picture(hass, "switch", _vm_switch_key(_vm_id(2), "Ubuntu Server")) == (
        f"{VM_ICON_PATH}/{_vm_id(2)}?token={token}"
    )
    assert _picture(hass, "switch", _vm_switch_key(None, "No ID VM")) == (
        f"{VM_ICON_PATH}/No%20ID%20VM?token={token}"
    )
    assert (
        _picture(hass, "switch", _vm_switch_key(_vm_id(3), "External"))
        == "https://example.com/vm.png"
    )
    for vm_id, name in ((_vm_id(4), "Unsafe"), (_vm_id(5), "Legacy")):
        assert _picture(hass, "switch", _vm_switch_key(vm_id, name)) is None, name


async def test_vm_switch_picture_survives_rename(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """Renaming a VM keeps its ID-based picture URL; removal drops it."""
    entry = await _setup(hass, mock_async_unraid_client, vms=_vms())
    key = _vm_switch_key(WIN_ID, "Windows 11")
    before = _picture(hass, "switch", key)
    assert before is not None
    coordinator = entry.runtime_data.coordinator

    vms = [
        vm.model_copy(update={"name": "Gaming PC"}) if vm.id == WIN_ID else vm
        for vm in coordinator.data.vms
    ]
    coordinator.async_set_updated_data(
        type(coordinator.data)(**{**coordinator.data.__dict__, "vms": vms})
    )
    await hass.async_block_till_done()
    assert _picture(hass, "switch", key) == before

    coordinator.async_set_updated_data(
        type(coordinator.data)(**{**coordinator.data.__dict__, "vms": []})
    )
    await hass.async_block_till_done()
    assert _picture(hass, "switch", key) is None


async def test_older_agents_leave_vm_pictures_unset(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """VMs from agents without icon fields keep the MDI icon."""
    await _setup(hass, mock_async_unraid_client)

    assert _picture(hass, "switch", _vm_switch_key("windows-10", "Windows 10")) is None


async def test_only_vm_switch_gets_picture(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """VM action buttons and telemetry sensors keep their semantic icons."""
    entry = await _setup(
        hass,
        mock_async_unraid_client,
        vms=_vms(),
        **{CONF_ENABLE_VM_DEVICES: True},
    )
    registry = er.async_get(hass)
    for registry_entry in er.async_entries_for_config_entry(registry, entry.entry_id):
        if registry_entry.disabled_by is not None:
            registry.async_update_entity(registry_entry.entity_id, disabled_by=None)
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()

    device = dr.async_get(hass).async_get_child_device_by_identifier(
        (DOMAIN, f"{ENTRY_ID}_vm_{WIN_ID}"), ENTRY_ID
    )
    assert device is not None
    vm_entities = set()
    pictured = set()
    for registry_entry in er.async_entries_for_device(registry, device.id):
        vm_entities.add(registry_entry.domain)
        state = hass.states.get(registry_entry.entity_id)
        assert state is not None, registry_entry.entity_id
        if ATTR_ENTITY_PICTURE in state.attributes:
            pictured.add(registry_entry.unique_id)

    assert pictured == {f"{ENTRY_ID}_{_vm_switch_key(WIN_ID, 'Windows 11')}"}
    assert {"button", "sensor", "switch"} <= vm_entities
    switch_id = registry.async_get_entity_id(
        "switch", DOMAIN, f"{ENTRY_ID}_{_vm_switch_key(WIN_ID, 'Windows 11')}"
    )
    state = hass.states.get(switch_id)
    assert ATTR_ENTITY_PICTURE in state.state_info["unrecorded_attributes"]


async def test_icon_proxy_serves_vm_icon(
    hass: HomeAssistant,
    hass_client_no_auth: ClientSessionGenerator,
    mock_async_unraid_client: MagicMock,
) -> None:
    """VM icons are fetched by VM ID, hardened and cached."""
    entry = await _setup(hass, mock_async_unraid_client, vms=_vms())
    client = await hass_client_no_auth()
    params = {"token": _token(entry), "v": WIN_HASH}

    for _ in range(2):
        response = await client.get(f"{VM_ICON_PATH}/{WIN_ID}", params=params)
        assert response.status == HTTPStatus.OK
        assert await response.read() == PNG
        assert response.headers["Content-Type"] == "image/png"
        assert response.headers["X-Content-Type-Options"] == "nosniff"
        assert response.headers["ETag"] == f'"{WIN_HASH}"'
        assert response.headers["Cache-Control"] == (
            "private, max-age=31536000, immutable"
        )

    mock_async_unraid_client.get_vm_icon.assert_awaited_once_with(WIN_ID, etag=None)
    mock_async_unraid_client.get_docker_icon.assert_not_awaited()
    # Docker and VM icons never share cache entries
    assert entry.runtime_data.icon_cache.get("docker", WIN_ID, WIN_HASH) is None


async def test_icon_proxy_serves_vm_icon_by_name_without_id(
    hass: HomeAssistant,
    hass_client_no_auth: ClientSessionGenerator,
    mock_async_unraid_client: MagicMock,
) -> None:
    """A VM without a libvirt UUID is fetched by its name."""
    entry = await _setup(hass, mock_async_unraid_client, vms=_vms())
    client = await hass_client_no_auth()

    response = await client.get(
        f"{VM_ICON_PATH}/No%20ID%20VM", params={"token": _token(entry)}
    )

    assert response.status == HTTPStatus.OK
    assert response.headers["Cache-Control"] == "private, no-cache"
    mock_async_unraid_client.get_vm_icon.assert_awaited_once_with("No ID VM", etag=None)


@pytest.mark.parametrize(
    ("path", "reason"),
    [
        ("vm/ffffffffffffffffffffffffffffffff", "unknown VM"),
        ("vm/Windows%2011", "name of a VM that has an ID"),
        (f"vm/{WIN_ID.upper()}", "non-canonical ID"),
        (f"vm/{_vm_id(3)}", "external icon only"),
        (f"vm/{_vm_id(5)}", "older agent"),
        ("vm/" + "x" * 256, "oversized identifier"),
        (f"docker/{WIN_ID}", "VM ID under the docker kind"),
    ],
)
async def test_icon_proxy_vm_not_found(
    hass: HomeAssistant,
    hass_client_no_auth: ClientSessionGenerator,
    mock_async_unraid_client: MagicMock,
    path: str,
    reason: str,
) -> None:
    """Only the canonical reference of a VM with a local icon reaches the agent."""
    entry = await _setup(hass, mock_async_unraid_client, vms=_vms())
    client = await hass_client_no_auth()

    response = await client.get(
        f"/api/unraid_management_agent/icon/{ENTRY_ID}/{path}",
        params={"token": _token(entry)},
    )

    assert response.status == HTTPStatus.NOT_FOUND, reason
    assert response.headers["Cache-Control"] == "no-store"
    mock_async_unraid_client.get_vm_icon.assert_not_awaited()
    mock_async_unraid_client.get_docker_icon.assert_not_awaited()


async def test_icon_proxy_rejects_bad_vm_tokens(
    hass: HomeAssistant,
    hass_client_no_auth: ClientSessionGenerator,
    mock_async_unraid_client: MagicMock,
) -> None:
    """VM icons need the entry's current token too."""
    entry = await _setup(hass, mock_async_unraid_client, vms=_vms())
    client = await hass_client_no_auth()
    old_token = _token(entry)

    for params in ({}, {"token": "wrong"}):
        response = await client.get(f"{VM_ICON_PATH}/{WIN_ID}", params=params)
        assert response.status == HTTPStatus.UNAUTHORIZED

    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    response = await client.get(f"{VM_ICON_PATH}/{WIN_ID}", params={"token": old_token})
    assert response.status == HTTPStatus.UNAUTHORIZED
    mock_async_unraid_client.get_vm_icon.assert_not_awaited()


@pytest.mark.parametrize(
    "result",
    [
        ResourceIcon(content=SVG, content_type="image/svg+xml"),
        ResourceIcon(content=SVG, content_type="image/png"),
        ResourceIcon(
            content=PNG + b"\x00" * (2 * 1024 * 1024), content_type="image/png"
        ),
        UnraidConnectionError("down"),
    ],
    ids=["svg", "svg-as-png", "oversized", "unreachable"],
)
async def test_icon_proxy_vm_upstream_failures(
    hass: HomeAssistant,
    hass_client_no_auth: ClientSessionGenerator,
    mock_async_unraid_client: MagicMock,
    result: Any,
) -> None:
    """Unsafe VM icon payloads never reach the browser."""
    entry = await _setup(hass, mock_async_unraid_client, vms=_vms())
    if isinstance(result, Exception):
        mock_async_unraid_client.get_vm_icon.side_effect = result
    else:
        mock_async_unraid_client.get_vm_icon.return_value = result
    client = await hass_client_no_auth()

    response = await client.get(
        f"{VM_ICON_PATH}/{WIN_ID}", params={"token": _token(entry)}
    )

    assert response.status == HTTPStatus.BAD_GATEWAY
    assert b"<svg" not in await response.read()
    assert response.headers["Cache-Control"] == "no-store"
    assert len(entry.runtime_data.icon_cache) == 0


async def test_diagnostics_redact_vm_icon_url(
    hass: HomeAssistant, mock_async_unraid_client: MagicMock
) -> None:
    """VM icon URLs are redacted from diagnostics."""
    entry = await _setup(hass, mock_async_unraid_client, vms=_vms())

    diagnostics = await async_get_config_entry_diagnostics(hass, entry)

    dumped = json.dumps(diagnostics, default=str)
    assert "example.com" not in dumped
    assert _token(entry) not in dumped
    windows = next(
        vm for vm in diagnostics["coordinator_data"]["vms"] if vm["id"] == WIN_ID
    )
    assert windows["icon_url"] == "**REDACTED**"
    assert windows["icon_hash"] == WIN_HASH
    assert windows["has_local_icon"] is True


def test_frontend_proxy_prefix_matches_icon_proxy_url() -> None:
    """The cards' URL allowlist accepts exactly the proxy URLs we emit."""
    source = (
        Path(__file__).parents[1] / "frontend" / "src" / "resource-icon.ts"
    ).read_text(encoding="utf-8")
    match = re.search(r'^const PROXY_PREFIX = "([^"]+)";$', source, re.MULTILINE)
    assert match is not None, "PROXY_PREFIX not found in resource-icon.ts"

    url = ICON_PROXY_URL.format(entry_id="entry", kind="docker", resource_id="plex")
    assert url == f"{match[1]}entry/docker/plex"
