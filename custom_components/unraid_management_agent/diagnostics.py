"""Diagnostics support for Unraid Management Agent."""

from __future__ import annotations

from typing import Any, Final, cast

from homeassistant.components.diagnostics import REDACTED, async_redact_data
from homeassistant.const import CONF_API_TOKEN, CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant
from pydantic import BaseModel

from . import UnraidConfigEntry
from .api.exceptions import redact_uma_tokens
from .const import LEGACY_ACKNOWLEDGED_DISK_IO_ERRORS

TO_REDACT = {
    LEGACY_ACKNOWLEDGED_DISK_IO_ERRORS,  # keyed by disk serial
    CONF_API_TOKEN,
    CONF_HOST,
    CONF_PORT,
    "ip",
    "ip_address",
    "mac",
    "mac_address",
    "serial",
    "serial_number",
    "cable_serial_number",
    "wwn",
    "sas_address",
    "attached_sas_address",
    "expander_sas_address",
    "hostname",
    "host",
    "gateway",
    "dns",
    "email",
    "password",
    "api_key",
    "token",
    "secret",
    # Alert rule notification targets: shoutrrr URLs can embed credentials
    "channels",
    # NUT upsc output per device: serials, SNMP device addresses
    "raw_variables",
    # Resource icon URLs can name private hosts; the proxy token is a secret
    "icon_url",
    "icon_token",
    "entity_picture",
    # Tailscale-in-Docker and container WebUI addresses can expose tailnet/private hosts
    "tailscale_ips",
    "dns_name",
    "web_ui_url",
}

# Keys redacted from persistent repair issue placeholders and data in
# Home Assistant diagnostics (supported in Home Assistant Core 2027.1+).
ISSUE_KEYS_TO_REDACT: Final[set[str]] = {
    CONF_API_TOKEN,
    CONF_HOST,
    CONF_PORT,
    "host",
    "hostname",
    "ip",
    "ip_address",
    "email",
    "password",
    "api_key",
    "token",
    "secret",
}


def _serialize_data(data: Any) -> Any:
    """Serialize Pydantic models and other data types to dict/list."""
    if data is None:
        return None

    # Check if it's a Pydantic model
    if isinstance(data, BaseModel):
        return data.model_dump()

    # Check if it's a dataclass with our UnraidData
    if hasattr(data, "__dataclass_fields__"):
        result = {}
        for field_name in data.__dataclass_fields__:
            field_value = getattr(data, field_name)
            result[field_name] = _serialize_data(field_value)
        return result

    # Handle lists
    if isinstance(data, list):
        return [_serialize_data(item) for item in data]

    # Handle dicts
    if isinstance(data, dict):
        return {key: _serialize_data(value) for key, value in data.items()}

    # Return as-is for primitives
    return data


def _scrub_uma_tokens(data: Any) -> Any:
    """Recursively redact embedded uma_* bearer token secrets in diagnostics values."""
    if isinstance(data, str):
        return redact_uma_tokens(data, replacement=REDACTED)
    if isinstance(data, list):
        return [_scrub_uma_tokens(item) for item in data]
    if isinstance(data, dict):
        return {
            (
                redact_uma_tokens(key, replacement=REDACTED)
                if isinstance(key, str)
                else key
            ): _scrub_uma_tokens(value)
            for key, value in data.items()
        }
    return data


def _auth_principal_summary(coordinator: Any) -> dict[str, Any] | None:
    """Return safe authorization principal metadata without token secrets."""
    principal = getattr(coordinator, "auth_me", None)
    if principal is None:
        return None
    return {
        "role": principal.role,
        "domains": list(principal.domains),
        "legacy": principal.legacy,
    }


def _collector_cadence(data: Any) -> list[dict[str, Any]]:
    """Return each collector's current cadence and why it runs at it."""
    status = getattr(data, "collectors", None)
    return [
        {
            "name": collector.name,
            "enabled": collector.enabled,
            "mode": collector.mode,
            "interval_seconds": collector.interval_seconds,
            "effective_interval_seconds": collector.effective_interval_seconds,
            "reason": collector.reason,
        }
        for collector in (status.collectors if status else None) or []
    ]


def _redact_boot_candidate_drives(coordinator_data: Any) -> Any:
    """Redact candidate drive IDs that embed drive serial numbers."""
    if not isinstance(coordinator_data, dict):
        return coordinator_data
    system_boot = coordinator_data.get("system_boot")
    if not isinstance(system_boot, dict):
        return coordinator_data
    candidates = system_boot.get("candidate_drives")
    if not isinstance(candidates, list):
        return coordinator_data
    redacted_candidates = [
        {**drive, "id": REDACTED}
        if isinstance(drive, dict) and drive.get("id")
        else drive
        for drive in candidates
    ]
    return {
        **coordinator_data,
        "system_boot": {
            **system_boot,
            "candidate_drives": redacted_candidates,
        },
    }


def _redact_assignable_disks(coordinator_data: Any) -> Any:
    """Redact assignable disk IDs that embed drive serial numbers."""
    if not isinstance(coordinator_data, dict):
        return coordinator_data
    assignable = coordinator_data.get("assignable_disks")
    if not isinstance(assignable, dict):
        return coordinator_data
    disks = assignable.get("disks")
    if not isinstance(disks, list):
        return coordinator_data
    redacted_disks = [
        {**disk, "id": REDACTED} if isinstance(disk, dict) and disk.get("id") else disk
        for disk in disks
    ]
    return {
        **coordinator_data,
        "assignable_disks": {
            **assignable,
            "disks": redacted_disks,
        },
    }


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: UnraidConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    coordinator = entry.runtime_data.coordinator

    # Serialize coordinator data (contains Pydantic models)
    coordinator_data = _redact_assignable_disks(
        _redact_boot_candidate_drives(_serialize_data(coordinator.data))
    )

    last_successful_update = coordinator.last_successful_update

    payload = {
        "entry": {
            "entry_id": entry.entry_id,
            "version": entry.version,
            "domain": entry.domain,
            "title": entry.title,
            "data": async_redact_data(entry.data, TO_REDACT),
            "options": async_redact_data(entry.options, TO_REDACT),
        },
        # Connection health: helps distinguish HA integration issues from a
        # stalled or unreachable Unraid Management Agent plugin.
        "coordinator_health": {
            "last_update_success": coordinator.last_update_success,
            "last_successful_update": last_successful_update.isoformat()
            if last_successful_update
            else None,
            "consecutive_failed_updates": coordinator.consecutive_failed_updates,
            "websocket_connected": coordinator.websocket_connected,
            "in_reboot_grace_period": coordinator.in_reboot_grace_period,
            # Agent collection mode (#280): None on agents without it. The
            # topic filter is None while the WebSocket receives every topic.
            "collection_mode": coordinator.collection_mode,
            "websocket_topics": coordinator.websocket_topics,
            # Safe RBAC principal metadata from /api/v1/auth/me (never secrets).
            "auth_principal": _auth_principal_summary(coordinator),
        },
        "collectors": _collector_cadence(coordinator.data),
        "coordinator_data": async_redact_data(coordinator_data, TO_REDACT),
    }
    return cast("dict[str, Any]", _scrub_uma_tokens(payload))
