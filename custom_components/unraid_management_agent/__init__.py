"""The Unraid Management Agent integration."""

from __future__ import annotations

import contextlib
import hashlib
import importlib
import importlib.util
import json
import logging
import sys
from collections.abc import Callable, Coroutine
from pathlib import Path
from typing import Any, Final

import probatio
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import (
    ATTR_CONFIG_ENTRY_ID,
    CONF_API_TOKEN,
    CONF_HOST,
    CONF_PORT,
    Platform,
)
from homeassistant.core import Event, HomeAssistant, ServiceCall, callback
from homeassistant.exceptions import (
    ConfigEntryAuthFailed,
    ConfigEntryNotReady,
    HomeAssistantError,
    ServiceValidationError,
)
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.service import async_register_admin_service
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import BASE_PRELOAD_PLATFORMS
from homeassistant.util import slugify

from .api import (
    UnraidAuthenticationError,
    UnraidClient,
    UnraidConnectionError,
    UnraidWebSocketClient,
)
from .cleanup import async_cleanup_stale_entities, async_remove_empty_devices
from .const import (
    CONF_ENABLE_WEBSOCKET,
    DEFAULT_ENABLE_WEBSOCKET,
    DOMAIN,
    LEGACY_ACKNOWLEDGED_DISK_IO_ERRORS,
    MANUFACTURER,
)
from .coordinator import (
    UnraidConfigEntry,
    UnraidData,
    UnraidDataUpdateCoordinator,
    UnraidRuntimeData,
    array_disks_absent,
    has_no_array_disks,
)
from .entity import (
    DOCKER_DEVICE,
    VMS_DEVICE,
    async_get_or_create_group_device,
    gpu_device_identifier,
    group_device_identifier,
    is_group_device_enabled,
)
from .frontend import _REGISTERED, async_register_frontend
from .nic import async_remove_nic_devices
from .presence import Presence, device_presence
from .service_target import is_read_only, resolve_service_target
from .vm_guest import VM_GUEST_KEY_PREFIX

# Service field constants
ATTR_CONTAINER_ID: Final = "container_id"
ATTR_VM_ID: Final = "vm_id"
ATTR_ENABLED: Final = "enabled"
ATTR_REMOVE_IMAGE: Final = "remove_image"

# Service schemas
SERVICE_CONTAINER_SCHEMA = probatio.Schema(
    {
        probatio.Optional(ATTR_CONFIG_ENTRY_ID): cv.string,
        probatio.Required(ATTR_CONTAINER_ID): cv.string,
    }
)

SERVICE_VM_SCHEMA = probatio.Schema(
    {
        probatio.Optional(ATTR_CONFIG_ENTRY_ID): cv.string,
        probatio.Required(ATTR_VM_ID): cv.string,
    }
)

SERVICE_CONTAINER_AUTOSTART_SCHEMA = probatio.Schema(
    {
        probatio.Optional(ATTR_CONFIG_ENTRY_ID): cv.string,
        probatio.Required(ATTR_CONTAINER_ID): cv.string,
        probatio.Required(ATTR_ENABLED): cv.boolean,
    }
)

SERVICE_CONTAINER_REMOVE_SCHEMA = probatio.Schema(
    {
        probatio.Optional(ATTR_CONFIG_ENTRY_ID): cv.string,
        probatio.Required(ATTR_CONTAINER_ID): cv.string,
        probatio.Optional(ATTR_REMOVE_IMAGE, default=False): cv.boolean,
    }
)

SERVICE_SERVER_SCHEMA = probatio.Schema(
    {probatio.Optional(ATTR_CONFIG_ENTRY_ID): cv.string}
)

# Re-export for backwards compatibility and for tests to patch
__all__ = [
    "ATTR_CONTAINER_ID",
    "ATTR_ENABLED",
    "ATTR_REMOVE_IMAGE",
    "ATTR_VM_ID",
    "UnraidClient",
    "UnraidConfigEntry",
    "UnraidDataUpdateCoordinator",
    "UnraidRuntimeData",
    "UnraidWebSocketClient",
]

_LOGGER = logging.getLogger(__name__)

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


def _make_entity_name_key(name: str) -> str:
    """Build a stable key from a user-facing name."""
    slug = slugify(name)
    name_hash = hashlib.md5(name.encode(), usedforsecurity=False).hexdigest()[:6]
    return f"{slug}_{name_hash}"


def _make_vm_key(vm_identifier: str, vm_name: str) -> str:
    """Build the canonical VM key used for registry migration."""
    if vm_identifier and vm_identifier != vm_name:
        return slugify(vm_identifier)
    return _make_entity_name_key(vm_name)


def _legacy_disk_key_fragment(disk_id: str) -> str:
    """Build the legacy sanitized disk identifier used by older releases."""
    return disk_id.replace(" ", "_").replace("/", "_").lower()


async def _async_migrate_legacy_entity_unique_ids(
    hass: HomeAssistant,
    entry: UnraidConfigEntry,
    coordinator: UnraidDataUpdateCoordinator,
) -> None:
    """Migrate legacy entity unique IDs to the current stable schemes."""
    data = coordinator.data
    if data is None:
        return

    registry = er.async_get(hass)
    registry_entries = er.async_entries_for_config_entry(registry, entry.entry_id)
    entries_by_unique_id = {
        (registry_entry.domain, registry_entry.unique_id): registry_entry
        for registry_entry in registry_entries
    }

    def migrate(
        domain: str, old_unique_id: str, new_unique_id: str, label: str
    ) -> None:
        if old_unique_id == new_unique_id:
            return

        source_entry = entries_by_unique_id.get((domain, old_unique_id))
        if source_entry is None:
            return

        if (domain, new_unique_id) in entries_by_unique_id:
            _LOGGER.debug(
                "Skipping legacy unique ID migration for %s because target already exists",
                label,
            )
            return

        try:
            updated_entry = registry.async_update_entity(
                source_entry.entity_id,
                new_unique_id=new_unique_id,
            )
        except ValueError as err:
            _LOGGER.warning(
                "Failed to migrate legacy unique ID for %s: %s",
                label,
                err,
            )
            return

        entries_by_unique_id.pop((domain, old_unique_id), None)
        entries_by_unique_id[(domain, new_unique_id)] = updated_entry
        _LOGGER.info("Migrated legacy unique ID for %s", label)

    if data.containers:
        for container in data.containers:
            container_id = getattr(container, "id", None) or getattr(
                container, "container_id", None
            )
            container_name = getattr(container, "name", None)
            if not container_id or not container_name:
                continue

            migrate(
                "switch",
                f"{entry.entry_id}_container_switch_{container_id}",
                f"{entry.entry_id}_container_{_make_entity_name_key(container_name)}",
                f"container {container_name}",
            )

    if data.vms:
        for vm in data.vms:
            vm_id = getattr(vm, "id", None) or getattr(vm, "name", None)
            vm_name = getattr(vm, "name", None)
            if not vm_id or not vm_name:
                continue

            new_unique_id = f"{entry.entry_id}_vm_{_make_vm_key(vm_id, vm_name)}"

            migrate(
                "switch",
                f"{entry.entry_id}_vm_switch_{vm_id}",
                new_unique_id,
                f"VM {vm_name}",
            )
            migrate(
                "switch",
                f"{entry.entry_id}_vm_{_make_entity_name_key(vm_name)}",
                new_unique_id,
                f"VM {vm_name}",
            )

    if data.disks:
        for disk in data.disks:
            disk_id = getattr(disk, "id", None) or getattr(disk, "name", None)
            if not disk_id:
                continue

            legacy_disk_id = _legacy_disk_key_fragment(disk_id)
            for sensor_type in ("usage", "health", "temperature"):
                migrate(
                    "sensor",
                    f"{entry.entry_id}_disk_{legacy_disk_id}_{sensor_type}",
                    f"{entry.entry_id}_disk_{disk_id}_{sensor_type}",
                    f"disk {disk_id} {sensor_type}",
                )

    if data.system:
        fans = getattr(data.system, "fans", []) or []
        seen_names: set[str] = set()
        for idx, fan in enumerate(fans):
            if isinstance(fan, dict):
                fan_name = fan.get("name") or f"fan_{idx}"
                normalized = fan_name
            else:
                fan_name = getattr(fan, "name", None) or f"fan_{idx}"
                normalized = getattr(fan, "normalized_name", fan_name)

            legacy_fan_name = fan_name
            normalized_key = normalized
            if normalized_key in seen_names:
                normalized_key = f"{normalized}_{idx}"

            seen_names.add(normalized_key)

            migrate(
                "sensor",
                f"{entry.entry_id}_fan_{legacy_fan_name.lower().replace(' ', '_')}",
                f"{entry.entry_id}_fan_{normalized_key.lower().replace(' ', '_')}",
                f"fan {legacy_fan_name}",
            )

    # GPU sensors migrated from single-GPU IDs to per-GPU indexed IDs.
    migrate(
        "sensor",
        f"{entry.entry_id}_gpu_utilization",
        f"{entry.entry_id}_gpu_0_utilization",
        "GPU utilization",
    )
    migrate(
        "sensor",
        f"{entry.entry_id}_gpu_temperature",
        f"{entry.entry_id}_gpu_0_temperature",
        "GPU temperature",
    )
    migrate(
        "sensor",
        f"{entry.entry_id}_gpu_power",
        f"{entry.entry_id}_gpu_0_power",
        "GPU power",
    )
    migrate(
        "sensor",
        f"{entry.entry_id}_gpu_energy",
        f"{entry.entry_id}_gpu_0_energy",
        "GPU energy",
    )


PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.SWITCH,
    Platform.BUTTON,
    Platform.NUMBER,
    Platform.EVENT,
    Platform.UPDATE,
]

# Platforms that only report state. In read-only mode nothing that can change
# the server (switches, buttons, numbers) is created. Update entities are kept:
# they still report available updates, but do not offer to install them.
READ_ONLY_PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.EVENT,
    Platform.UPDATE,
]
CONTROL_DOMAINS: frozenset[str] = frozenset(
    str(platform) for platform in PLATFORMS if platform not in READ_ONLY_PLATFORMS
)


@callback
def _async_remove_control_entities(
    hass: HomeAssistant, entry: UnraidConfigEntry
) -> None:
    """Remove switch/button/number entities left from before read-only was enabled."""
    registry = er.async_get(hass)
    for entity in er.async_entries_for_config_entry(registry, entry.entry_id):
        if entity.domain in CONTROL_DOMAINS:
            registry.async_remove(entity.entity_id)


@callback
def _async_cleanup_disabled_option_devices(
    hass: HomeAssistant,
    entry: UnraidConfigEntry,
    coordinator: UnraidDataUpdateCoordinator,
) -> None:
    """Clean up child devices and entities when their corresponding options are disabled."""
    device_registry = dr.async_get(hass)
    entity_registry = er.async_get(hass)
    server = device_registry.async_get_device_by_identifier(
        (DOMAIN, entry.entry_id), entry.entry_id
    )
    if server is None:
        return

    # 1. Container devices option disabled: reparent container and Docker group entities to server device, remove devices
    if not coordinator.is_container_devices_enabled():
        container_prefix = f"{entry.entry_id}_container_"
        docker_group_identifier = group_device_identifier(entry.entry_id, DOCKER_DEVICE)
        for device in (
            *dr.async_child_entries_for_config_entry(device_registry, entry.entry_id),
            *dr.async_entries_for_config_entry(device_registry, entry.entry_id),
        ):
            if device.id == server.id:
                continue
            if any(
                domain == DOMAIN
                and (
                    identifier.startswith(container_prefix)
                    or identifier == docker_group_identifier
                )
                for domain, identifier in device.identifiers
            ):
                for entity in er.async_entries_for_device(
                    entity_registry, device.id, include_disabled_entities=True
                ):
                    entity_registry.async_update_entity(
                        entity.entity_id, device_id=server.id
                    )
                device_registry.async_remove_device(device.id)

    # 2. VM devices option disabled: remove per-VM sensors, reparent VM switches/buttons and VMs group entities to server, remove devices
    if not coordinator.is_vm_devices_enabled():
        vm_prefix = f"{entry.entry_id}_vm_"
        vm_guest_prefix = f"{entry.entry_id}_{VM_GUEST_KEY_PREFIX}"
        vms_group_identifier = group_device_identifier(entry.entry_id, VMS_DEVICE)
        for entity in er.async_entries_for_config_entry(
            entity_registry, entry.entry_id
        ):
            if entity.domain == "sensor" and entity.unique_id.startswith(
                (vm_prefix, vm_guest_prefix)
            ):
                entity_registry.async_remove(entity.entity_id)

        for device in (
            *dr.async_child_entries_for_config_entry(device_registry, entry.entry_id),
            *dr.async_entries_for_config_entry(device_registry, entry.entry_id),
        ):
            if device.id == server.id:
                continue
            if any(
                domain == DOMAIN
                and (
                    identifier.startswith(vm_prefix)
                    or identifier == vms_group_identifier
                )
                for domain, identifier in device.identifiers
            ):
                for entity in er.async_entries_for_device(
                    entity_registry, device.id, include_disabled_entities=True
                ):
                    entity_registry.async_update_entity(
                        entity.entity_id, device_id=server.id
                    )
                device_registry.async_remove_device(device.id)

    # 3. GPU devices option disabled: reparent GPU entities to server device, remove GPU devices
    if not coordinator.is_gpu_devices_enabled():
        gpu_prefix = gpu_device_identifier(entry.entry_id, "")
        for device in dr.async_entries_for_config_entry(
            device_registry, entry.entry_id
        ):
            if device.id == server.id:
                continue
            if any(
                domain == DOMAIN and identifier.startswith(gpu_prefix)
                for domain, identifier in device.identifiers
            ):
                for entity in er.async_entries_for_device(
                    entity_registry, device.id, include_disabled_entities=True
                ):
                    entity_registry.async_update_entity(
                        entity.entity_id, device_id=server.id
                    )
                device_registry.async_remove_device(device.id)

    # 4. Hwmon devices option disabled: reparent hwmon entities to server device, remove hwmon devices
    if not coordinator.is_hwmon_devices_enabled():
        hwmon_prefix = f"{entry.entry_id}_hwmon_"
        for device in dr.async_entries_for_config_entry(
            device_registry, entry.entry_id
        ):
            if device.id == server.id:
                continue
            if any(
                domain == DOMAIN and identifier.startswith(hwmon_prefix)
                for domain, identifier in device.identifiers
            ):
                for entity in er.async_entries_for_device(
                    entity_registry, device.id, include_disabled_entities=True
                ):
                    entity_registry.async_update_entity(
                        entity.entity_id, device_id=server.id
                    )
                device_registry.async_remove_device(device.id)


@callback
def _async_move_child_devices_to_groups(
    hass: HomeAssistant,
    entry: UnraidConfigEntry,
    coordinator: UnraidDataUpdateCoordinator,
) -> None:
    """
    Move container and VM child devices under the Docker and VMs devices.

    Earlier releases made them child devices of the server device. The device
    registry can't reparent a child device, and removing a device removes its
    entities, so each one's entities are detached first, the child device is
    removed and created again under its new parent, and the entities are
    attached to it again. Entities keep their unique and entity IDs, settings
    and history. The registry restores the removed device from its deleted
    devices, so the device keeps its ID (and the device automations using it),
    area, name, labels and disabled state.
    """
    device_registry = dr.async_get(hass)
    entity_registry = er.async_get(hass)
    children = dr.async_child_entries_for_config_entry(device_registry, entry.entry_id)
    for group, prefix in (
        (DOCKER_DEVICE, f"{entry.entry_id}_container_"),
        (VMS_DEVICE, f"{entry.entry_id}_vm_"),
    ):
        if not is_group_device_enabled(coordinator, group):
            continue
        to_move = [
            child
            for child in children
            if any(
                domain == DOMAIN and identifier.startswith(prefix)
                for domain, identifier in child.identifiers
            )
        ]
        if not to_move:
            continue
        parent = async_get_or_create_group_device(coordinator, group)
        if parent is None:
            continue
        for child in to_move:
            if child.parent_device_id == parent.id:
                continue
            entity_ids = [
                entity.entity_id
                for entity in er.async_entries_for_device(
                    entity_registry, child.id, include_disabled_entities=True
                )
            ]
            for entity_id in entity_ids:
                entity_registry.async_update_entity(entity_id, device_id=None)
            device_registry.async_remove_device(child.id)
            try:
                moved = device_registry.async_get_or_create_child(
                    config_entry_id=entry.entry_id,
                    config_subentry_id=child.config_subentry_id,
                    identifiers=set(child.identifiers),
                    name=child.name,
                    parent_device_id=parent.id,
                )
            except HomeAssistantError as err:
                _LOGGER.warning("Could not move device %s: %s", child.name, err)
                try:
                    # Put it back where it was, with its entities
                    moved = device_registry.async_get_or_create_child(
                        config_entry_id=entry.entry_id,
                        config_subentry_id=child.config_subentry_id,
                        identifiers=set(child.identifiers),
                        name=child.name,
                        parent_device_id=child.parent_device_id,
                    )
                except HomeAssistantError:
                    # The entities stay, without a device, until their
                    # platform sets them up again on the device it creates.
                    continue
            for entity_id in entity_ids:
                entity_registry.async_update_entity(entity_id, device_id=moved.id)
            _LOGGER.debug("Moved device %s under %s", child.name, parent.name)


# Parity entities are not created on pool-only servers (no Unraid array disks).
# Registry entries left from before are disabled by the integration, and enabled
# again if the server later reports array disks. Each entry is (domain, key).
PARITY_ENTITY_KEYS: tuple[tuple[str, str], ...] = (
    ("sensor", "parity_progress"),
    ("sensor", "next_parity_check"),
    ("sensor", "last_parity_check"),
    ("binary_sensor", "parity_check_running"),
    ("binary_sensor", "parity_valid"),
    ("binary_sensor", "parity_check_scheduled"),
    ("button", "parity_check_start"),
    ("button", "parity_check_stop"),
    ("button", "parity_check_pause"),
    ("button", "parity_check_resume"),
)

# Client methods behind the parity actions; refused on pool-only servers.
PARITY_SERVICE_METHODS: frozenset[str] = frozenset(
    {
        "start_parity_check",
        "stop_parity_check",
        "pause_parity_check",
        "resume_parity_check",
    }
)


@callback
def _async_sync_parity_entities(
    hass: HomeAssistant,
    entry: UnraidConfigEntry,
    coordinator: UnraidDataUpdateCoordinator,
) -> None:
    """
    Disable parity entities on pool-only servers; re-enable them otherwise.

    Unknown disk counts leave the registry unchanged.
    """
    no_array_disks = array_disks_absent(coordinator.data)
    if no_array_disks is None:
        return
    parity_ids = {
        (domain, f"{entry.entry_id}_{key}") for domain, key in PARITY_ENTITY_KEYS
    }
    registry = er.async_get(hass)
    for registry_entry in er.async_entries_for_config_entry(registry, entry.entry_id):
        if (registry_entry.domain, registry_entry.unique_id) not in parity_ids:
            continue
        entity_id = registry_entry.entity_id
        if no_array_disks and registry_entry.disabled_by is None:
            _LOGGER.info("Disabling %s: server has no Unraid array disks", entity_id)
            registry.async_update_entity(
                entity_id, disabled_by=er.RegistryEntryDisabler.INTEGRATION
            )
        elif (
            not no_array_disks
            and registry_entry.disabled_by is er.RegistryEntryDisabler.INTEGRATION
        ):
            _LOGGER.info("Re-enabling %s: server reports array disks", entity_id)
            registry.async_update_entity(entity_id, disabled_by=None)


@callback
def _array_started(data: UnraidData | None) -> bool:
    """Return True if the agent reports the Unraid array as started."""
    if data is None or data.array is None:
        return False
    return str(data.array.state or "").lower() == "started"


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up Unraid Management Agent integration."""
    # Register dashboard card frontend
    await async_register_frontend(hass)
    # Register services once at integration level (not per entry)
    await async_setup_services(hass)
    _register_reload_code(hass)
    return True


# Issue ID prefixes of the repair issues earlier versions raised
_LEGACY_REPAIR_ISSUE_PREFIXES: Final = (
    "array_parity_invalid_",
    "connection_",
    "disk_health_",
    "parity_check_stuck_",
    "share_fuse_fallback_",
)


@callback
def _async_remove_legacy_repairs(hass: HomeAssistant, entry: UnraidConfigEntry) -> None:
    """
    Delete repair issues and the I/O error acknowledgements of older versions.

    Server health (disk temperature, SMART, I/O errors, parity, share FUSE
    fallback, connection) is reported by entities, not repair issues (#268).
    """
    registry = ir.async_get(hass)
    for domain, issue_id in list(registry.issues):
        if domain == DOMAIN and issue_id.startswith(_LEGACY_REPAIR_ISSUE_PREFIXES):
            ir.async_delete_issue(hass, DOMAIN, issue_id)
    if LEGACY_ACKNOWLEDGED_DISK_IO_ERRORS in entry.options:
        options = dict(entry.options)
        options.pop(LEGACY_ACKNOWLEDGED_DISK_IO_ERRORS)
        hass.config_entries.async_update_entry(entry, options=options)


async def async_setup_entry(hass: HomeAssistant, entry: UnraidConfigEntry) -> bool:
    """Set up Unraid Management Agent from a config entry."""
    global _RUNNING_CODE  # noqa: PLW0603
    if _RUNNING_CODE is None:
        _RUNNING_CODE = await hass.async_add_executor_job(_code_signature)
    _async_remove_legacy_repairs(hass, entry)
    host = entry.data[CONF_HOST]
    port = entry.data[CONF_PORT]
    enable_websocket = entry.options.get(
        CONF_ENABLE_WEBSOCKET,
        entry.data.get(CONF_ENABLE_WEBSOCKET, DEFAULT_ENABLE_WEBSOCKET),
    )

    # Create UnraidClient using Home Assistant's shared client session (inject-websession)
    session = async_get_clientsession(hass)
    client = UnraidClient(
        host=host,
        port=port,
        session=session,
        api_token=entry.data.get(CONF_API_TOKEN),
    )

    # Test connection
    try:
        await client.health_check()
    except UnraidConnectionError as err:
        raise ConfigEntryNotReady(f"Failed to connect to Unraid server: {err}") from err
    except UnraidAuthenticationError as err:
        # Start reauth instead of retrying setup forever with a rejected token
        raise ConfigEntryAuthFailed(
            translation_domain=DOMAIN,
            translation_key="auth_failed",
        ) from err
    except Exception as err:
        raise ConfigEntryNotReady(
            f"Unexpected error connecting to Unraid server: {err}"
        ) from err

    # Create coordinator (now passing entry as per HA best practice)
    coordinator = UnraidDataUpdateCoordinator(
        hass,
        entry=entry,
        client=client,
        enable_websocket=enable_websocket,
    )

    # Fetch initial data
    await coordinator.async_config_entry_first_refresh()

    # Migrate known legacy unique IDs before platforms are set up so existing
    # registry entries keep their original entity_ids instead of creating _2 duplicates.
    await _async_migrate_legacy_entity_unique_ids(hass, entry, coordinator)

    # Store runtime data using the new pattern
    read_only = is_read_only(entry)
    platforms = READ_ONLY_PLATFORMS if read_only else PLATFORMS
    entry.runtime_data = UnraidRuntimeData(
        coordinator=coordinator, client=client, platforms=platforms
    )
    _async_sync_parity_entities(hass, entry, coordinator)
    if read_only:
        _async_remove_control_entities(hass, entry)
    if not coordinator.is_nic_devices_enabled():
        # Network card devices were turned off (or never on): drop leftovers.
        async_remove_nic_devices(hass, entry)

    # Register the server device up front: the Docker and VMs devices link to
    # it and storage child devices reference it by registry id, so it must
    # exist before any platform loads.
    system = coordinator.data.system if coordinator.data else None
    dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, entry.entry_id)},
        name=(system.hostname if system else None) or "Unraid",
        manufacturer=MANUFACTURER,
    )
    _async_cleanup_disabled_option_devices(hass, entry, coordinator)
    _async_move_child_devices_to_groups(hass, entry, coordinator)

    # Set up platforms
    await hass.config_entries.async_forward_entry_setups(entry, platforms)
    async_remove_empty_devices(hass, entry)

    # Start WebSocket for real-time updates
    if enable_websocket:
        await coordinator.async_start_websocket()

    # Parity entities were set up for this answer. Unraid only changes the array
    # disk layout while the array is stopped, so re-check it when the array
    # starts or the agent answers again after being unreachable (it may have
    # restarted), not on every update. Reload if the answer has changed. Unknown
    # counts, at setup or later (such as a failed array fetch), keep the re-check
    # pending until the agent reports them.
    no_array_disks_at_setup = has_no_array_disks(coordinator.data)
    array_was_started = _array_started(coordinator.data)
    array_recheck_pending = array_disks_absent(coordinator.data) is None
    parity_reload_scheduled = False
    cleaned_data: UnraidData | None = None

    # Register stale entity cleanup: removes entity registry entries for items
    # no longer returned by the API. A poll publishes a new snapshot while
    # WebSocket events update the current one in place, so it runs once per poll,
    # and on every event while an entity awaits removal so a reappearance resets
    # its grace period.
    @callback
    def _on_coordinator_update() -> None:
        nonlocal array_was_started, array_recheck_pending, parity_reload_scheduled
        nonlocal cleaned_data
        if coordinator.data is not cleaned_data or coordinator.stale_entity_candidates:
            cleaned_data = coordinator.data
            async_cleanup_stale_entities(hass, entry, coordinator)
        if not coordinator.last_update_success:
            array_recheck_pending = True
            return
        array_started = _array_started(coordinator.data)
        if array_started and not array_was_started:
            array_recheck_pending = True
        array_was_started = array_started
        if not array_recheck_pending or parity_reload_scheduled:
            return
        no_array_disks = array_disks_absent(coordinator.data)
        if no_array_disks is None:
            return
        array_recheck_pending = False
        if no_array_disks != no_array_disks_at_setup:
            parity_reload_scheduled = True
            _LOGGER.info(
                "Array disk configuration changed; reloading to update parity entities"
            )
            hass.config_entries.async_schedule_reload(entry.entry_id)

    entry.async_on_unload(coordinator.async_add_listener(_on_coordinator_update))

    _listen_for_restart_repairs(
        hass
    )  # before the sweep: a repair raised in between is caught
    _clear_marketplace_restart(hass)
    await _clear_restart_if_same_code(hass)
    return True


async def async_remove_config_entry_device(
    hass: HomeAssistant,
    entry: UnraidConfigEntry,
    device_entry: dr.DeviceEntry,
) -> bool:
    """
    Allow removing a VM, container, GPU, storage, ZFS pool, network card or sensor controller device once gone.

    The server device itself, and VMs, containers, GPUs, storage controllers,
    enclosures, ZFS pools, network cards or USB sensor controllers that the agent
    still reports, cannot be removed.
    """
    runtime = getattr(entry, "runtime_data", None)
    if runtime is None or not runtime.coordinator.last_update_success:
        return False
    data = runtime.coordinator.data
    for domain, identifier in device_entry.identifiers:
        if domain == DOMAIN:
            presence = device_presence(data, entry.entry_id, identifier)
            if presence is not None:
                return presence is Presence.ABSENT
    return False


async def async_unload_entry(hass: HomeAssistant, entry: UnraidConfigEntry) -> bool:
    """Unload a config entry."""
    if unload_ok := await hass.config_entries.async_unload_platforms(
        entry, entry.runtime_data.platforms
    ):
        # Stop WebSocket if running
        await entry.runtime_data.coordinator.async_stop_websocket()
        # Close the client session
        await entry.runtime_data.client.close()
        # The last entry going also covers reload_code: the fresh module registers its own listener.
        if not any(
            e is not entry and e.state is ConfigEntryState.LOADED
            for e in hass.config_entries.async_entries(DOMAIN)
        ) and (unsub := hass.data.get(DOMAIN, {}).pop("repair_unsub", None)):
            unsub()

    return unload_ok


async def async_reload_entry(hass: HomeAssistant, entry: UnraidConfigEntry) -> None:
    """Reload config entry when options change."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_setup_services(hass: HomeAssistant) -> None:
    """Set up services for Unraid Management Agent."""
    # No "already registered" guard: reload_code runs async_setup again and
    # registering a service twice just replaces its handler with the new code.

    async def _async_service_call(
        coordinator: UnraidDataUpdateCoordinator,
        api_call: Callable[[], Coroutine[Any, Any, Any]],
        translation_key: str,
        *,
        placeholders: dict[str, str] | None = None,
    ) -> None:
        """Execute a service action with standard error handling."""
        try:
            await api_call()
            await coordinator.async_request_refresh()
        except Exception as err:
            _LOGGER.error("Service %s failed: %s", translation_key, err)
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key=translation_key,
                translation_placeholders=placeholders,
            ) from err

    # Service definitions: (service_name, api_method_name, translation_key, schema, id_attr, id_placeholder)
    container_services: list[tuple[str, str, str]] = [
        ("container_start", "start_container", "container_start_failed"),
        ("container_stop", "stop_container", "container_stop_failed"),
        ("container_restart", "restart_container", "container_restart_failed"),
        ("container_pause", "pause_container", "container_pause_failed"),
        ("container_resume", "unpause_container", "container_resume_failed"),
    ]

    vm_services: list[tuple[str, str, str]] = [
        ("vm_start", "start_vm", "vm_start_failed"),
        ("vm_stop", "stop_vm", "vm_stop_failed"),
        ("vm_restart", "restart_vm", "vm_restart_failed"),
        ("vm_pause", "pause_vm", "vm_pause_failed"),
        ("vm_resume", "resume_vm", "vm_resume_failed"),
        ("vm_hibernate", "hibernate_vm", "vm_hibernate_failed"),
        ("vm_force_stop", "force_stop_vm", "vm_force_stop_failed"),
        ("vm_reset", "reset_vm", "vm_reset_failed"),
    ]

    no_arg_services: list[tuple[str, str, str]] = [
        ("array_start", "start_array", "array_start_failed"),
        ("array_stop", "stop_array", "array_stop_failed"),
        (
            "array_clear_disk_stats",
            "clear_array_disk_stats",
            "array_clear_disk_stats_failed",
        ),
        ("parity_check_start", "start_parity_check", "parity_check_start_failed"),
        ("parity_check_stop", "stop_parity_check", "parity_check_stop_failed"),
        ("parity_check_pause", "pause_parity_check", "parity_check_pause_failed"),
        ("parity_check_resume", "resume_parity_check", "parity_check_resume_failed"),
    ]

    def _make_handler(
        method_name: str,
        translation_key: str,
        id_attr: str | None = None,
        id_placeholder: str | None = None,
    ) -> Callable[[ServiceCall], Coroutine[Any, Any, None]]:
        """Create a service handler bound to a specific API method."""

        async def handler(call: ServiceCall) -> None:
            coordinator = resolve_service_target(hass, call)
            if method_name in PARITY_SERVICE_METHODS and has_no_array_disks(
                coordinator.data
            ):
                raise ServiceValidationError(
                    translation_domain=DOMAIN,
                    translation_key="no_parity_array",
                )
            args: tuple[Any, ...] = ()
            placeholders: dict[str, str] | None = None
            if id_attr and id_placeholder:
                resource_id: str = call.data[id_attr]
                args = (resource_id,)
                placeholders = {id_placeholder: resource_id}

            async def _api_call() -> Any:
                return await getattr(coordinator.client, method_name)(*args)

            await _async_service_call(
                coordinator,
                _api_call,
                translation_key,
                placeholders=placeholders,
            )

        return handler

    # Register container services
    for svc_name, method, tkey in container_services:
        hass.services.async_register(
            DOMAIN,
            svc_name,
            _make_handler(method, tkey, ATTR_CONTAINER_ID, "container_id"),
            schema=SERVICE_CONTAINER_SCHEMA,
        )

    # Register VM services
    for svc_name, method, tkey in vm_services:
        hass.services.async_register(
            DOMAIN,
            svc_name,
            _make_handler(method, tkey, ATTR_VM_ID, "vm_id"),
            schema=SERVICE_VM_SCHEMA,
        )

    # Register no-argument services
    for svc_name, method, tkey in no_arg_services:
        hass.services.async_register(
            DOMAIN,
            svc_name,
            _make_handler(method, tkey),
            schema=SERVICE_SERVER_SCHEMA,
        )

    async def _handle_container_remove(call: ServiceCall) -> None:
        coordinator = resolve_service_target(hass, call)
        container_id: str = call.data[ATTR_CONTAINER_ID]
        remove_image: bool = call.data[ATTR_REMOVE_IMAGE]

        async def _api_call() -> Any:
            return await coordinator.client.remove_container(
                container_id,
                remove_image=remove_image,
            )

        await _async_service_call(
            coordinator,
            _api_call,
            "container_remove_failed",
            placeholders={"container_id": container_id},
        )

    async def _handle_container_set_autostart(call: ServiceCall) -> None:
        coordinator = resolve_service_target(hass, call)
        container_id: str = call.data[ATTR_CONTAINER_ID]
        enabled: bool = call.data[ATTR_ENABLED]

        async def _api_call() -> Any:
            return await coordinator.client.set_container_autostart(
                container_id, enabled=enabled
            )

        await _async_service_call(
            coordinator,
            _api_call,
            "container_set_autostart_failed",
            placeholders={"container_id": container_id},
        )

    hass.services.async_register(
        DOMAIN,
        "container_remove",
        _handle_container_remove,
        schema=SERVICE_CONTAINER_REMOVE_SCHEMA,
    )
    hass.services.async_register(
        DOMAIN,
        "container_set_autostart",
        _handle_container_set_autostart,
        schema=SERVICE_CONTAINER_AUTOSTART_SCHEMA,
    )

    total = len(container_services) + len(vm_services) + len(no_arg_services) + 2
    _LOGGER.info("Registered %d services for Unraid Management Agent", total)


def _import_code(package: str) -> None:
    """
    Import the new code in the import executor, not the event loop.

    After an unload HA still lists "<domain>.<platform>" as loaded, so it
    would import the new modules in the event loop (and warn about it);
    once they are in sys.modules its own import is a cache hit.
    """
    module = importlib.import_module(package)
    # The new module's list, plus what HA preloads with a package (diagnostics, ...).
    for name in (*module.PLATFORMS, *BASE_PRELOAD_PLATFORMS):
        if importlib.util.find_spec(f"{package}.{name}") is not None:
            importlib.import_module(f"{package}.{name}")


def _syntax_error() -> str | None:
    """Return the first .py file of the package that does not compile, as "file line N: msg"."""
    root = Path(__file__).parent
    for path in sorted(p for p in root.rglob("*.py") if "__pycache__" not in p.parts):
        try:
            compile(path.read_bytes(), str(path), "exec")
        except (SyntaxError, ValueError) as err:
            line = getattr(err, "lineno", None)
            return f"{path.relative_to(root)} line {line}: {getattr(err, 'msg', err)}"
    return None


def _forget_code(
    hass: HomeAssistant, package: str, domain: str
) -> list[tuple[dict, str, Any]]:
    """
    Drop a package's modules so the next setup imports them from disk again.

    Home Assistant keeps its own copy of each imported integration module
    (hass.data["components"], keyed "<domain>" and "<domain>.<platform>") next
    to Python's sys.modules; both have to go. Returns what was dropped as
    (cache, name, module), for _restore_code.
    """
    dropped = []
    for cache, root in (
        (sys.modules, package),
        (hass.data.get("components", {}), domain),
        (hass.data.get("missing_platforms", {}), domain),
    ):
        for name in [n for n in cache if n == root or n.startswith(root + ".")]:
            dropped.append((cache, name, cache.pop(name)))
    importlib.invalidate_caches()  # a file added since the last import may not be found
    return dropped


def _restore_code(
    hass: HomeAssistant,
    package: str,
    domain: str,
    dropped: list[tuple[dict, str, Any]],
) -> None:
    """Swap the new modules out and the ones _forget_code dropped back in."""
    _forget_code(hass, package, domain)
    for cache, name, module in dropped:
        cache[name] = module
    # The import system also keeps the module as an attribute of its parent package
    if (
        parent := sys.modules.get(package.rpartition(".")[0])
    ) and package in sys.modules:
        setattr(parent, domain, sys.modules[package])


_RELOADING = "unraid_management_agent_reloading"


def _stop_repair_listener(hass: HomeAssistant) -> None:
    """Stop the Marketplace repair listener, if one is running."""
    if unsub := hass.data.get(DOMAIN, {}).pop("repair_unsub", None):
        unsub()


_CODE_VERSION = json.loads((Path(__file__).parent / "manifest.json").read_text())[
    "version"
]


def _fire_hot_reload(
    hass: HomeAssistant, call: ServiceCall, *, ok: bool, error: str | None = None
) -> None:
    """
    Fire the hot_reload event, as every integration with ha-hot-reload does.

    One automation can then notify about all of them. The version is the code running
    now: this module is the new one after a reload, the old one after a rollback.
    """
    running = getattr(sys.modules.get(__name__), "_CODE_VERSION", _CODE_VERSION)
    data = {"domain": DOMAIN, "ok": ok, "version": running, "error": error}
    hass.bus.async_fire("hot_reload", data, context=call.context)


def _code_signature() -> str | None:
    """sha256 of the .py files and the manifest's requirements (blocking: run in the executor)."""
    root = Path(__file__).parent
    try:
        digest = hashlib.sha256()
        for path in sorted(
            p for p in root.rglob("*.py") if "__pycache__" not in p.parts
        ):
            digest.update(str(path.relative_to(root)).encode())
            digest.update(path.read_bytes())
        manifest = json.loads((root / "manifest.json").read_text())
        digest.update(json.dumps(manifest.get("requirements", [])).encode())
    except OSError:
        return None
    return digest.hexdigest()


# The Python this import is, hashed once: an options reload runs setup again on the same
# modules, and reload_code imports fresh ones, which start at None.
_RUNNING_CODE: str | None = None


def _clear_marketplace_restart(hass: HomeAssistant, *, same_code: bool = False) -> None:
    """
    Drop Marketplace's "restart to finish the update" repairs for Unraid Management Agent.

    Marketplace cannot see reload_code, so they would stay until a restart. Called from
    entry setup, it uses the new code's version even when the old handler did the reload;
    a repair for any other version still waits, unless ``same_code``: the Python on disk
    is the code running, so the update changed only the frontend.
    """
    for (domain, issue_id), issue in list(ir.async_get(hass).issues.items()):
        if (
            domain == "marketplace"
            and issue_id.startswith("restart_required_")
            and issue.issue_domain == DOMAIN
            and (
                same_code
                or issue_id.rsplit("/", 1)[-1].removeprefix("v") == _CODE_VERSION
            )
        ):
            ir.async_delete_issue(hass, domain, issue_id)


async def _clear_restart_if_same_code(hass: HomeAssistant) -> None:
    """Drop our restart repairs when the Python on disk is the code running (frontend-only)."""
    if (
        _RUNNING_CODE is not None
        and await hass.async_add_executor_job(_code_signature) == _RUNNING_CODE
    ):
        _clear_marketplace_restart(hass, same_code=True)
        # The card URL's digest was built when the frontend was first registered: rebuild it.
        hass.data.pop(_REGISTERED, None)
        await async_register_frontend(hass)


def _listen_for_restart_repairs(hass: HomeAssistant) -> None:
    """One listener for the domain, however many entries (the repair comes after the files)."""
    data = hass.data.setdefault(DOMAIN, {})
    if "repair_unsub" in data:
        return

    async def _on_issue(event: Event) -> None:
        if (
            event.data.get("action") in ("create", "update")
            and event.data.get("domain") == "marketplace"
            and str(event.data.get("issue_id", "")).startswith("restart_required_")
        ):
            await _clear_restart_if_same_code(hass)

    data["repair_unsub"] = hass.bus.async_listen(
        "repairs_issue_registry_updated", _on_issue
    )


@callback
def _register_reload_code(hass: HomeAssistant) -> None:
    """
    Dev: unraid_management_agent.reload_code loads the Python files from disk.

    A syntax error is found before anything is unloaded; an error while importing or
    setting up puts the previous code back (in memory only: a module imported lazily
    later loads the new file).
    """

    async def _async_setup_component() -> None:
        # Registers the services again, so they run the code now in sys.modules
        if not await sys.modules[__name__].async_setup(hass, {}):
            raise HomeAssistantError(f"{DOMAIN} async_setup returned False")

    async def _async_roll_back(entries: list, previous: list) -> None:
        """Put the code that ran before back and set the entries up on it."""
        platforms = getattr(sys.modules.get(__name__), "PLATFORMS", ())
        for entry in entries:
            if entry.state is ConfigEntryState.SETUP_ERROR:
                # HA never unloads a failed setup, but the new code may have set platforms
                # up before it failed: their entities would outlive the rollback.
                for platform in platforms:
                    with contextlib.suppress(ValueError):  # platform never set up
                        await hass.config_entries.async_forward_entry_unload(
                            entry, platform
                        )
            if not await hass.config_entries.async_unload(entry.entry_id):
                raise HomeAssistantError(
                    f"{DOMAIN}'s new code failed and {entry.title} did not unload, "
                    "so the previous code was not put back; restart Home Assistant"
                )
        # An entry that failed setup is not unloaded, so its listener may still run.
        _stop_repair_listener(hass)
        _restore_code(hass, __name__, DOMAIN, previous)
        await _async_setup_component()
        for entry in entries:
            await hass.config_entries.async_setup(entry.entry_id)
        # A retry (the device is offline) is not a failure of the old code.
        failed = [
            e.title
            for e in entries
            if e.state not in (ConfigEntryState.LOADED, ConfigEntryState.SETUP_RETRY)
        ]
        if failed:
            raise HomeAssistantError(
                f"{DOMAIN}'s new code failed, and the previous code did not set up "
                f"{failed} again either; restart Home Assistant"
            )

    async def _reload_code(call: ServiceCall) -> None:
        # A plain hass.data key, so it survives the module swap.
        if hass.data.get(_RELOADING):
            raise HomeAssistantError(f"{DOMAIN} is already reloading its code")
        hass.data[_RELOADING] = True
        try:
            await _reload(call)
        except Exception as err:
            _fire_hot_reload(hass, call, ok=False, error=str(err))
            raise
        else:
            _fire_hot_reload(hass, call, ok=True)
        finally:
            hass.data.pop(_RELOADING, None)

    async def _reload(call: ServiceCall) -> None:
        # Checked before anything is unloaded, so a typo costs nothing.
        if problem := await hass.async_add_executor_job(_syntax_error):
            raise HomeAssistantError(
                f"{DOMAIN} was not reloaded: {problem}. The running code is unchanged"
            )
        # Disabled and ignored entries are never set up, so they are not ours to reload.
        entries = hass.config_entries.async_entries(
            DOMAIN, include_ignore=False, include_disabled=False
        )
        for entry in entries:
            if not await hass.config_entries.async_unload(entry.entry_id):
                raise HomeAssistantError(
                    f"{DOMAIN} did not unload; restart Home Assistant instead"
                )
        _stop_repair_listener(hass)  # the fresh module registers its own
        previous = _forget_code(hass, __name__, DOMAIN)
        try:
            await hass.async_add_import_executor_job(_import_code, __name__)
            await _async_setup_component()
        except Exception as err:
            await _async_roll_back(entries, previous)
            # This handler stays registered, so the action works again once the code is fixed.
            raise HomeAssistantError(
                f"{DOMAIN}'s new code did not load ({err}), so the previous code is "
                f"running again. Fix it and call {DOMAIN}.reload_code again"
            ) from err
        failed = [
            e.title
            for e in entries
            if not await hass.config_entries.async_setup(e.entry_id)
        ]
        # A setup error is the new code's fault; a retry (the device is offline) is not.
        if any(e.state is ConfigEntryState.SETUP_ERROR for e in entries):
            await _async_roll_back(entries, previous)
            raise HomeAssistantError(
                f"{DOMAIN}'s new code did not set up {failed}, so the previous code "
                "is running again; see the log"
            )
        if failed:
            raise HomeAssistantError(
                f"{DOMAIN} did not set up again for {failed}; see the log"
            )

    async_register_admin_service(hass, DOMAIN, "reload_code", _reload_code)
