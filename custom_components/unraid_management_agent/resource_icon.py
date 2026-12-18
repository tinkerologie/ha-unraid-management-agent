"""
Resource icons: entity picture URLs and the Home Assistant icon proxy.

Docker and VM resources carry icon metadata from the Management Agent
(``has_local_icon``, ``icon_hash``, ``icon_url``). Local icons live on the
Unraid server behind the agent's API token, so browsers load them through
:class:`UnraidResourceIconView`, which authenticates each request with an
opaque per-config-entry token in the URL. See ADR 0006.

Each resource kind plugs in through :data:`ICON_SOURCES`, which says how to
find a resource in coordinator data and how to fetch its icon from the agent.
"""

from __future__ import annotations

import asyncio
import hmac
import logging
import re
import secrets
import time
from collections import OrderedDict
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass, replace
from enum import StrEnum
from http import HTTPStatus
from typing import TYPE_CHECKING, Any, Final
from urllib.parse import quote, urlencode, urlsplit

from aiohttp import hdrs, web
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.http import HomeAssistantView
from homeassistant.util.hass_dict import HassKey

from .api import ResourceIcon, UnraidAPIError, UnraidClient, UnraidNotFoundError
from .api.icons import valid_icon_hash, validate_resource_icon
from .const import DOMAIN

if TYPE_CHECKING:
    from .coordinator import UnraidConfigEntry, UnraidData, UnraidRuntimeData

_LOGGER = logging.getLogger(__name__)

ICON_PROXY_URL: Final = f"/api/{DOMAIN}/icon/{{entry_id}}/{{kind}}/{{resource_id}}"
_VIEW_REGISTERED: Final[HassKey[bool]] = HassKey(f"{DOMAIN}_icon_view_registered")

# Cache bounds: icons are small, but each may be up to 2 MiB
ICON_CACHE_TTL: Final = 3600.0  # seconds, matches the agent's max-age
ICON_CACHE_MAX_ENTRIES: Final = 256
ICON_CACHE_MAX_BYTES: Final = 16 * 1024 * 1024

_MAX_RESOURCE_ID_LENGTH: Final = 255
_MAX_ICON_URL_LENGTH: Final = 2048
_VM_ID_PATTERN: Final = re.compile(r"[0-9a-f]{32}")
_IMMUTABLE: Final = "private, max-age=31536000, immutable"
_REVALIDATE: Final = "private, no-cache"
_NO_STORE: Final = {hdrs.CACHE_CONTROL: "no-store"}


def new_icon_token() -> str:
    """Return a fresh opaque token for one config entry's icon URLs."""
    return secrets.token_urlsafe(32)


# Icon sources ---------------------------------------------------------------


class UnraidIconKind(StrEnum):
    """Resource kinds with icons, as named in proxy URLs."""

    DOCKER = "docker"
    VM = "vm"


@dataclass(frozen=True, slots=True)
class UnraidIconSource:
    """How the proxy finds a resource of one kind and fetches its icon."""

    find: Callable[[UnraidData, str], Any | None]
    fetch: Callable[[UnraidClient, str, str | None], Awaitable[ResourceIcon | None]]


def _find_container(data: UnraidData, name: str) -> Any | None:
    """Find a container by name, the identity container entities use."""
    for container in data.containers or []:
        if getattr(container, "name", None) == name:
            return container
    return None


async def _fetch_docker_icon(
    client: UnraidClient, name: str, etag: str | None
) -> ResourceIcon | None:
    return await client.get_docker_icon(name, etag=etag)


def vm_icon_ref(vm: Any) -> str | None:
    """
    Return the one reference a VM's icon is proxied and fetched under.

    The libvirt UUID (32 lowercase hex, as the agent publishes it) survives
    renames, so it is preferred; VMs without one fall back to their name.
    """
    vm_id = getattr(vm, "id", None)
    if isinstance(vm_id, str) and _VM_ID_PATTERN.fullmatch(vm_id):
        return vm_id
    name = getattr(vm, "name", None)
    return name if isinstance(name, str) and name else None


def _find_vm(data: UnraidData, ref: str) -> Any | None:
    """Find a VM by its canonical icon reference only."""
    for vm in data.vms or []:
        if vm_icon_ref(vm) == ref:
            return vm
    return None


async def _fetch_vm_icon(
    client: UnraidClient, ref: str, etag: str | None
) -> ResourceIcon | None:
    return await client.get_vm_icon(ref, etag=etag)


# Kinds the proxy serves; a kind is added by registering its source here
ICON_SOURCES: Final[Mapping[str, UnraidIconSource]] = {
    UnraidIconKind.DOCKER: UnraidIconSource(
        find=_find_container, fetch=_fetch_docker_icon
    ),
    UnraidIconKind.VM: UnraidIconSource(find=_find_vm, fetch=_fetch_vm_icon),
}


# URL resolution -------------------------------------------------------------


def _icon_hash(resource: Any) -> str | None:
    return valid_icon_hash(getattr(resource, "icon_hash", None))


def _has_local_icon(resource: Any) -> bool:
    return getattr(resource, "has_local_icon", None) is True


def valid_external_icon_url(value: Any) -> str | None:
    """
    Return ``value`` if it is a safe external icon URL, else None.

    Accepts only http(s) URLs with a host, a valid port and no embedded
    credentials, whitespace or control characters.
    """
    if not isinstance(value, str) or not 0 < len(value) <= _MAX_ICON_URL_LENGTH:
        return None
    if any(char.isspace() or ord(char) < 0x20 or ord(char) == 0x7F for char in value):
        return None
    try:
        parts = urlsplit(value)
        _ = parts.port  # raises ValueError for an out-of-range port
    except ValueError:
        return None
    if parts.scheme not in ("http", "https") or not parts.hostname:
        return None
    if parts.username is not None or parts.password is not None:
        return None
    return value


def resolve_resource_icon_url(
    entry: UnraidConfigEntry,
    kind: str,
    resource_id: str | None,
    resource: Any | None,
) -> str | None:
    """
    Return the picture URL for a resource, local icon first.

    The local icon goes through the proxy with the entry's token and, when
    known, its hash as a cache-busting ``v`` parameter. Without a local icon
    (or a ``resource_id`` to proxy it under) a valid external ``icon_url`` is
    used; otherwise None.
    """
    if resource is None:
        return None
    if resource_id and _has_local_icon(resource):
        path = ICON_PROXY_URL.format(
            entry_id=entry.entry_id,
            kind=kind,
            resource_id=quote(resource_id, safe=""),
        )
        query = {"token": entry.runtime_data.icon_token}
        if icon_hash := _icon_hash(resource):
            query["v"] = icon_hash
        return f"{path}?{urlencode(query)}"
    return valid_external_icon_url(getattr(resource, "icon_url", None))


# Cache ----------------------------------------------------------------------


# (kind, resource_id, icon_hash, etag sent to the agent)
type _LoadKey = tuple[str, str, str | None, str | None]


@dataclass(slots=True)
class _CachedIcon:
    icon: ResourceIcon
    icon_hash: str | None
    expires: float


class UnraidIconCache:
    """
    Bounded in-memory LRU cache of proxied icons for one config entry.

    Entries are keyed by ``(kind, resource_id)`` and hold the ``icon_hash``
    they were fetched for, so a new hash is a miss and replaces the old icon.
    """

    def __init__(
        self,
        max_entries: int = ICON_CACHE_MAX_ENTRIES,
        max_bytes: int = ICON_CACHE_MAX_BYTES,
        ttl: float = ICON_CACHE_TTL,
    ) -> None:
        """Create an empty cache."""
        self.max_entries = max_entries
        self.max_bytes = max_bytes
        self.ttl = ttl
        self.total_bytes = 0
        self._entries: OrderedDict[tuple[str, str], _CachedIcon] = OrderedDict()
        # In-flight agent fetches, shared by concurrent requests
        self.loads: dict[_LoadKey, asyncio.Task[ResourceIcon | None]] = {}

    def __len__(self) -> int:
        """Return the number of cached icons."""
        return len(self._entries)

    def get(
        self, kind: str, resource_id: str, icon_hash: str | None
    ) -> _CachedIcon | None:
        """Return the cached icon for this hash, fresh or expired."""
        key = (kind, resource_id)
        cached = self._entries.get(key)
        if cached is None or cached.icon_hash != icon_hash:
            return None
        self._entries.move_to_end(key)
        return cached

    def put(
        self, kind: str, resource_id: str, icon_hash: str | None, icon: ResourceIcon
    ) -> None:
        """Store an icon, evicting least recently used ones past the bounds."""
        key = (kind, resource_id)
        self._discard(key)
        if len(icon.content) > self.max_bytes:
            return
        self._entries[key] = _CachedIcon(icon, icon_hash, time.monotonic() + self.ttl)
        self.total_bytes += len(icon.content)
        while (
            len(self._entries) > self.max_entries or self.total_bytes > self.max_bytes
        ):
            self._discard(next(iter(self._entries)))

    def refresh(self, cached: _CachedIcon) -> None:
        """Extend a cached icon's lifetime after the agent revalidated it."""
        cached.expires = time.monotonic() + self.ttl

    def clear(self) -> None:
        """Drop every cached icon."""
        self._entries.clear()
        self.total_bytes = 0

    def _discard(self, key: tuple[str, str]) -> None:
        if (old := self._entries.pop(key, None)) is not None:
            self.total_bytes -= len(old.icon.content)


# Loading --------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class _IconLoad:
    """One fetch of a resource's icon from the agent."""

    source: UnraidIconSource
    kind: str
    resource_id: str
    icon_hash: str | None
    cached: _CachedIcon | None
    etag: str | None

    @property
    def key(self) -> _LoadKey:
        # The ETag sent decides what a 304 means, so it is part of the key
        return (self.kind, self.resource_id, self.icon_hash, self.etag)


async def _load_icon(data: UnraidRuntimeData, load: _IconLoad) -> ResourceIcon | None:
    """
    Fetch, validate and cache an icon.

    Returns the icon to serve, or None when the agent confirmed the
    browser's own copy (the request's ETag) is current.
    """
    icon = await load.source.fetch(data.client, load.resource_id, load.etag)
    if icon is None:
        if load.cached is None:
            return None
        data.icon_cache.refresh(load.cached)
        return load.cached.icon
    validate_resource_icon(icon.content_type, icon.content)
    # Sources are pluggable: never cache or echo a malformed ETag
    icon = replace(icon, etag=valid_icon_hash(icon.etag))
    data.icon_cache.put(load.kind, load.resource_id, load.icon_hash, icon)
    return icon


def _forget_load(
    loads: dict[_LoadKey, asyncio.Task[ResourceIcon | None]],
    key: _LoadKey,
    task: asyncio.Task[ResourceIcon | None],
) -> None:
    if loads.get(key) is task:
        del loads[key]
    # Every waiter may have gone away; mark the outcome as retrieved
    if not task.cancelled():
        task.exception()


# Proxy view -----------------------------------------------------------------


def _etag_matches(header: str | None, etag: str | None) -> bool:
    """Return True if an If-None-Match header covers ``etag`` (weak match)."""
    if not header or not etag:
        return False
    for candidate in (part.strip() for part in header.split(",")):
        if candidate == "*" or candidate.removeprefix("W/").strip('"') == etag:
            return True
    return False


def _browser_etag(header: str | None) -> str | None:
    """Return the single ETag a browser revalidates with, if valid."""
    if not header or "," in header:
        return None
    return valid_icon_hash(header.strip().removeprefix("W/").strip('"'))


def _loaded_entry(hass: HomeAssistant, entry_id: str) -> UnraidConfigEntry | None:
    entry = hass.config_entries.async_get_entry(entry_id)
    if entry is None or entry.domain != DOMAIN:
        return None
    if entry.state is not ConfigEntryState.LOADED:
        return None
    return entry


def _token_valid(entry: UnraidConfigEntry, token: str | None) -> bool:
    if not token:
        return False
    return hmac.compare_digest(token.encode(), entry.runtime_data.icon_token.encode())


class UnraidResourceIconView(HomeAssistantView):
    """
    Serve local resource icons from the agent on Home Assistant's origin.

    Browsers cannot send the agent's API token (and may not reach the server
    at all), so this view fetches icons with the entry's client. Image
    elements cannot send Home Assistant credentials either, so requests are
    authenticated with the entry's opaque icon token instead.
    """

    url = ICON_PROXY_URL
    name = f"api:{DOMAIN}:icon"
    requires_auth = False

    def __init__(self, hass: HomeAssistant) -> None:
        """Bind the view to Home Assistant."""
        self.hass = hass

    async def get(
        self, request: web.Request, entry_id: str, kind: str, resource_id: str
    ) -> web.StreamResponse:
        """Return a resource's icon."""
        entry = _loaded_entry(self.hass, entry_id)
        # Returned, not raised: a raised 401 counts as a failed login, and
        # stale icon URLs in open tabs would get users' own IPs banned.
        if entry is None or not _token_valid(entry, request.query.get("token")):
            return web.Response(status=HTTPStatus.UNAUTHORIZED, headers=_NO_STORE)

        source = ICON_SOURCES.get(kind)
        coordinator = entry.runtime_data.coordinator
        resource = (
            source.find(coordinator.data, resource_id)
            if source is not None
            and coordinator.data is not None
            and len(resource_id) <= _MAX_RESOURCE_ID_LENGTH
            else None
        )
        if source is None or resource is None or not _has_local_icon(resource):
            return web.Response(status=HTTPStatus.NOT_FOUND, headers=_NO_STORE)

        icon_hash = _icon_hash(resource)
        cache: UnraidIconCache = entry.runtime_data.icon_cache
        cached = cache.get(kind, resource_id, icon_hash)
        if_none_match = request.headers.get(hdrs.IF_NONE_MATCH)

        if cached is not None and cached.expires > time.monotonic():
            return self._icon_response(request, cached.icon, icon_hash, if_none_match)

        # Revalidate a cached copy, or let the agent check the browser's copy
        etag = cached.icon.etag if cached else _browser_etag(if_none_match)
        try:
            icon = await self._shared_load(
                entry, _IconLoad(source, kind, resource_id, icon_hash, cached, etag)
            )
        except UnraidNotFoundError:
            return web.Response(status=HTTPStatus.NOT_FOUND, headers=_NO_STORE)
        except UnraidAPIError as err:
            _LOGGER.debug("Icon for %s %s unavailable: %s", kind, resource_id, err)
            return web.Response(status=HTTPStatus.BAD_GATEWAY, headers=_NO_STORE)
        except asyncio.CancelledError:
            # The shared load was cancelled by unload, not this request
            current = asyncio.current_task()
            if current is not None and current.cancelling():
                raise
            return web.Response(status=HTTPStatus.BAD_GATEWAY, headers=_NO_STORE)

        if icon is None:
            # The browser's copy is current; nothing to cache
            return self._not_modified(request, etag, icon_hash)
        return self._icon_response(request, icon, icon_hash, if_none_match)

    def _shared_load(
        self, entry: UnraidConfigEntry, load: _IconLoad
    ) -> Awaitable[ResourceIcon | None]:
        """
        Join or start the one agent fetch for this icon request.

        Concurrent cold-cache requests share a single fetch. It runs as an
        entry background task, so a request going away does not cancel it
        for the others, and unloading the entry cancels it.
        """
        loads = entry.runtime_data.icon_cache.loads
        key = load.key
        task = loads.get(key)
        if task is None:
            task = entry.async_create_background_task(
                self.hass,
                _load_icon(entry.runtime_data, load),
                f"{DOMAIN} icon {load.kind}",
            )
            if not task.done():
                loads[key] = task
                task.add_done_callback(lambda done: _forget_load(loads, key, done))
        return asyncio.shield(task)

    @staticmethod
    def _headers(
        request: web.Request, etag: str | None, icon_hash: str | None
    ) -> dict[str, str]:
        # Immutable only when the URL names the hash of the bytes served: the
        # agent can serve a changed file before the next collection updates it
        versioned = (
            icon_hash is not None
            and request.query.get("v") == icon_hash
            and etag in (None, icon_hash)
        )
        headers: dict[str, str] = {
            hdrs.CACHE_CONTROL: _IMMUTABLE if versioned else _REVALIDATE,
            hdrs.X_CONTENT_TYPE_OPTIONS: "nosniff",
            hdrs.CONTENT_SECURITY_POLICY: "default-src 'none'",
            # Icons are for Home Assistant's own pages; other sites cannot embed
            # them (or probe which tokens are valid) cross-origin
            hdrs.CROSS_ORIGIN_RESOURCE_POLICY: "same-origin",
        }
        if etag:
            headers[hdrs.ETAG] = f'"{etag}"'
        return headers

    def _not_modified(
        self, request: web.Request, etag: str | None, icon_hash: str | None
    ) -> web.Response:
        return web.Response(
            status=HTTPStatus.NOT_MODIFIED,
            headers=self._headers(request, etag, icon_hash),
        )

    def _icon_response(
        self,
        request: web.Request,
        icon: ResourceIcon,
        icon_hash: str | None,
        if_none_match: str | None,
    ) -> web.Response:
        etag = icon.etag or icon_hash
        if _etag_matches(if_none_match, etag):
            return self._not_modified(request, etag, icon_hash)
        return web.Response(
            body=icon.content,
            content_type=icon.content_type,
            headers=self._headers(request, etag, icon_hash),
        )


@callback
def async_register_icon_view(hass: HomeAssistant) -> None:
    """Register the icon proxy once per Home Assistant instance."""
    if hass.data.get(_VIEW_REGISTERED) or "http" not in hass.config.components:
        return
    hass.http.register_view(UnraidResourceIconView(hass))
    hass.data[_VIEW_REGISTERED] = True
