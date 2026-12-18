# ruff: noqa: S106  # dummy tokens for tests
"""Test fetching resource icons from the Management Agent."""

from __future__ import annotations

import aiohttp
import pytest
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from pytest_homeassistant.test_util.aiohttp import AiohttpClientMocker

from custom_components.unraid_management_agent.api import (
    ContainerInfo,
    UnraidAPIError,
    UnraidAuthenticationError,
    UnraidClient,
    UnraidConnectionError,
    UnraidNotFoundError,
    UnraidTimeoutError,
    VMInfo,
)
from custom_components.unraid_management_agent.api.icons import validate_resource_icon

BASE = "http://192.0.2.10:8043/api/v1"
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
SVG = b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>'


def _client(hass: HomeAssistant) -> UnraidClient:
    return UnraidClient(
        "192.0.2.10", 8043, session=async_get_clientsession(hass), api_token="secret"
    )


def test_container_model_defaults_icon_fields_for_older_agents() -> None:
    """Older agents omit the icon keys; the model still parses."""
    container = ContainerInfo.model_validate({"id": "abc", "name": "plex"})
    assert container.icon_url is None
    assert container.has_local_icon is False
    assert container.icon_hash is None


def test_container_model_reads_icon_fields() -> None:
    """Newer agents publish icon metadata on each container."""
    container = ContainerInfo.model_validate(
        {
            "name": "plex",
            "icon_url": "https://example.com/plex.png",
            "has_local_icon": True,
            "icon_hash": "0123456789abcdef",
        }
    )
    assert container.icon_url == "https://example.com/plex.png"
    assert container.has_local_icon is True
    assert container.icon_hash == "0123456789abcdef"


def test_container_model_treats_null_has_local_icon_as_false() -> None:
    """An explicit null cannot fail validation of the whole container list."""
    container = ContainerInfo.model_validate({"name": "plex", "has_local_icon": None})
    assert container.has_local_icon is False


async def test_get_docker_icon_returns_raster_bytes(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    """A local raster icon comes back with its type and ETag."""
    aioclient_mock.get(
        f"{BASE}/docker/my%20app/icon",
        content=PNG,
        headers={"Content-Type": "image/png", "ETag": '"0123456789abcdef"'},
    )

    icon = await _client(hass).get_docker_icon("my app")

    assert icon is not None
    assert icon.content == PNG
    assert icon.content_type == "image/png"
    assert icon.etag == "0123456789abcdef"
    headers = aioclient_mock.mock_calls[0][3]
    assert headers["Authorization"] == "Bearer secret"
    assert "If-None-Match" not in headers


async def test_get_docker_icon_revalidates_with_etag(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    """A matching ETag returns None (not modified) without a body."""
    aioclient_mock.get(f"{BASE}/docker/plex/icon", status=304)

    icon = await _client(hass).get_docker_icon("plex", etag="0123456789abcdef")

    assert icon is None
    assert aioclient_mock.mock_calls[0][3]["If-None-Match"] == '"0123456789abcdef"'


@pytest.mark.parametrize(
    "etag",
    ['"not a hash"', '"<script>"', '"ABCDEF0123456789"', '"' + "a" * 65 + '"', '""'],
    ids=["spaces", "markup", "upper-case", "too-long", "empty"],
)
async def test_get_docker_icon_drops_malformed_etag(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, etag: str
) -> None:
    """An ETag that is not an icon hash is dropped, never echoed or cached."""
    aioclient_mock.get(
        f"{BASE}/docker/plex/icon",
        content=PNG,
        headers={"Content-Type": "image/png", "ETag": etag},
    )

    icon = await _client(hass).get_docker_icon("plex")

    assert icon is not None
    assert icon.etag is None


@pytest.mark.parametrize(
    ("status", "error"),
    [
        (404, UnraidNotFoundError),
        (401, UnraidAuthenticationError),
        (503, UnraidAPIError),
    ],
)
async def test_get_docker_icon_maps_error_status(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    status: int,
    error: type[Exception],
) -> None:
    """Agent errors map to the client's error types."""
    aioclient_mock.get(f"{BASE}/docker/plex/icon", status=status, json={})

    with pytest.raises(error):
        await _client(hass).get_docker_icon("plex")


@pytest.mark.parametrize(
    ("content_type", "content"),
    [
        ("image/svg+xml", SVG),
        ("text/html", b"<html></html>"),
        ("image/png", SVG),
        ("image/png", b"\x89PNG\r\n\x1a\n" + b"\x00" * (2 * 1024 * 1024)),
    ],
    ids=["svg", "html", "svg-labelled-png", "oversized"],
)
async def test_get_docker_icon_rejects_non_raster_or_oversized(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    content_type: str,
    content: bytes,
) -> None:
    """Only raster icons up to 2 MiB are accepted."""
    aioclient_mock.get(
        f"{BASE}/docker/plex/icon",
        content=content,
        headers={"Content-Type": content_type},
    )

    with pytest.raises(UnraidAPIError) as err:
        await _client(hass).get_docker_icon("plex")
    assert err.value.error_code == "INVALID_ICON"


async def test_get_docker_icon_wraps_connection_errors(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    """Transport failures surface as connection errors."""
    aioclient_mock.get(f"{BASE}/docker/plex/icon", exc=TimeoutError)
    with pytest.raises(UnraidTimeoutError):
        await _client(hass).get_docker_icon("plex")

    aioclient_mock.clear_requests()
    aioclient_mock.get(f"{BASE}/docker/plex/icon", exc=aiohttp.ClientError)
    with pytest.raises(UnraidConnectionError):
        await _client(hass).get_docker_icon("plex")


async def test_get_docker_icon_rejects_declared_oversize_before_reading(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    """A Content-Length above the cap is refused without reading the body."""
    aioclient_mock.get(
        f"{BASE}/docker/plex/icon",
        content=PNG,
        headers={"Content-Type": "image/png", "Content-Length": str(3 * 1024 * 1024)},
    )

    with pytest.raises(UnraidAPIError) as err:
        await _client(hass).get_docker_icon("plex")
    assert err.value.error_code == "INVALID_ICON"


@pytest.mark.parametrize(
    ("content_type", "content"),
    [
        ("image/jpeg", b"\xff\xd8\xff\xe0rest"),
        ("image/gif", b"GIF89a rest"),
        ("image/webp", b"RIFF\x00\x00\x00\x00WEBPVP8 "),
        ("image/x-icon", b"\x00\x00\x01\x00rest"),
        ("IMAGE/PNG; charset=binary", PNG),
    ],
)
def test_validate_resource_icon_accepts_raster_types(
    content_type: str, content: bytes
) -> None:
    """Every allowlisted raster type passes with matching bytes."""
    assert (
        validate_resource_icon(content_type, content)
        == content_type.split(";", maxsplit=1)[0].lower()
    )


@pytest.mark.parametrize(
    ("content_type", "content"),
    [
        ("image/webp", b"RIFF\x00\x00\x00\x00WAVEfmt "),
        ("image/png", b""),
        (None, PNG),
    ],
    ids=["riff-not-webp", "empty", "no-type"],
)
def test_validate_resource_icon_rejects(
    content_type: str | None, content: bytes
) -> None:
    """Non-image RIFF, empty bodies and undeclared types are refused."""
    with pytest.raises(UnraidAPIError):
        validate_resource_icon(content_type, content)


VM_ID = "0123456789abcdef0123456789abcdef"


def test_vm_model_defaults_icon_fields_for_older_agents() -> None:
    """Older agents omit the icon keys on VMs; the model still parses."""
    vm = VMInfo.model_validate({"id": VM_ID, "name": "Windows 11"})
    assert vm.icon_url is None
    assert vm.has_local_icon is False
    assert vm.icon_hash is None


def test_vm_model_reads_icon_fields() -> None:
    """Newer agents publish icon metadata on each VM."""
    vm = VMInfo.model_validate(
        {
            "id": VM_ID,
            "name": "Windows 11",
            "icon_url": "https://example.com/win.png",
            "has_local_icon": True,
            "icon_hash": "0123456789abcdef",
        }
    )
    assert vm.icon_url == "https://example.com/win.png"
    assert vm.has_local_icon is True
    assert vm.icon_hash == "0123456789abcdef"


def test_vm_model_treats_null_has_local_icon_as_false() -> None:
    """An explicit null cannot fail validation of the whole VM list."""
    vm = VMInfo.model_validate({"name": "Windows 11", "has_local_icon": None})
    assert vm.has_local_icon is False


async def test_get_vm_icon_returns_raster_bytes(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    """A VM's local icon is fetched by VM ID with its ETag."""
    aioclient_mock.get(
        f"{BASE}/vm/{VM_ID}/icon",
        content=PNG,
        headers={"Content-Type": "image/png", "ETag": '"0123456789abcdef"'},
    )

    icon = await _client(hass).get_vm_icon(VM_ID)

    assert icon is not None
    assert icon.content == PNG
    assert icon.etag == "0123456789abcdef"
    assert aioclient_mock.mock_calls[0][3]["Authorization"] == "Bearer secret"


async def test_get_vm_icon_quotes_names_and_revalidates(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    """VM names are path-encoded; a matching ETag returns None."""
    aioclient_mock.get(f"{BASE}/vm/Windows%2011%2F..%3F/icon", status=304)

    icon = await _client(hass).get_vm_icon("Windows 11/..?", etag="0123456789abcdef")

    assert icon is None
    assert aioclient_mock.mock_calls[0][3]["If-None-Match"] == '"0123456789abcdef"'


@pytest.mark.parametrize(
    ("content_type", "content", "error"),
    [
        ("image/svg+xml", SVG, UnraidAPIError),
        ("image/png", SVG, UnraidAPIError),
        (None, None, UnraidNotFoundError),
    ],
    ids=["svg", "svg-labelled-png", "not-found"],
)
async def test_get_vm_icon_rejects_unsafe_or_missing(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    content_type: str | None,
    content: bytes | None,
    error: type[Exception],
) -> None:
    """SVG and missing VM icons never come back as icons."""
    if content is None:
        aioclient_mock.get(f"{BASE}/vm/{VM_ID}/icon", status=404, json={})
    else:
        aioclient_mock.get(
            f"{BASE}/vm/{VM_ID}/icon",
            content=content,
            headers={"Content-Type": content_type},
        )

    with pytest.raises(error):
        await _client(hass).get_vm_icon(VM_ID)
