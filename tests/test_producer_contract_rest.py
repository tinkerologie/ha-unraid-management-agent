"""Wire contracts consumed by the vendored REST client."""

import json

import pytest
from pydantic import ValidationError

from custom_components.unraid_management_agent.api.exceptions import (
    UnraidAPIError,
    UnraidConflictError,
    UnraidForbiddenError,
    UnraidInsufficientStorageError,
    UnraidNotFoundError,
    UnraidValidationError,
)
from tests.producer_contract import assert_values, fixture, request


@pytest.fixture(autouse=True)
def _prevent_owned_http_session(monkeypatch: pytest.MonkeyPatch) -> None:
    """Fail if a contract test tries to leave the offline response adapter."""
    from unittest.mock import Mock

    monkeypatch.setattr(
        "aiohttp.ClientSession", Mock(side_effect=AssertionError("Unexpected I/O"))
    )


NETWORK = {
    "syslog.port": 514,
    "syslog.enabled": True,
    "syslog.running": True,
    "services_enabled": 2,
    "services_running": 2,
}
for name, port in {
    "smb": 445,
    "nfs": 2049,
    "afp": 548,
    "ftp": 21,
    "ssh": 22,
    "telnet": 23,
    "avahi": 5353,
    "netbios": 137,
    "wsd": 3702,
    "wireguard": None,
    "upnp": None,
    "ntp": 123,
}.items():
    NETWORK.update(
        {
            f"{name}.port": port,
            f"{name}.enabled": name == "smb",
            f"{name}.running": name == "smb",
        }
    )

ZFS_LIST = {
    "0.name": "sample",
    "0.corrupted_file_count": 1,
    "0.corrupted_file_paths": ["/mnt/sample/example.bin"],
    "1.corrupted_file_count": 0,
    "1.corrupted_file_paths": [],
    "2.corrupted_file_count": None,
    "2.corrupted_file_paths": [],
}
NOTIFICATIONS = {
    "notifications.0.id": "sample-notification",
    "notifications.0.subject": "Example",
    "notifications.0.importance": "info",
    "notifications.0.timestamp": "2026-01-01T00:00:00Z",
}
OVERVIEW = {
    "unread.info": 1,
    "unread.warning": 0,
    "unread.alert": 0,
    "unread.total": 1,
    "archive.total": 0,
}
UPS = {
    "load_percent": 0,
    "battery_charge_percent": None,
    "power_watts": None,
    "runtime_left_seconds": None,
}
NUT = {
    "installed": True,
    "running": True,
    "statuses.0.device_name": "sample-ups",
    "statuses.1.device_name": "sample-ats",
    "statuses.0.battery_runtime_seconds": None,
    "statuses.0.realpower_watts": None,
}
DISKS_METADATA = {
    "0.id": "WDC_WD160EDGZ-11B2DA0_PARITY0",
    "0.name": "parity",
    "0.firmware_revision": "85.00A85",
    "0.interface_type": "sata",
    "0.bytes_per_sector": 512,
    "0.partitions.0.name": "sdb1",
    "0.partitions.0.fs_type": None,
    "0.partitions.0.size_bytes": 16000900611584,
    "0.partitions.0.part_label": None,
    "0.partitions.0.part_type": "0fc63daf-8483-4772-8e79-3d69d8477de4",
    "1.id": "Samsung_SSD_980_PRO_2TB_CACHE0",
    "1.name": "cache",
    "1.firmware_revision": "5B2QGXA7",
    "1.interface_type": "nvme",
    "1.bytes_per_sector": 4096,
    "1.partitions.0.name": "nvme0n1p1",
    "1.partitions.0.fs_type": "btrfs",
    "1.partitions.0.size_bytes": 2000397885440,
    "1.partitions.0.part_label": "cache_pool",
    "1.partitions.0.part_type": "0fc63daf-8483-4772-8e79-3d69d8477de4",
    "2.name": "disk3",
    "2.status": "DISK_NP",
    "2.firmware_revision": None,
    "2.interface_type": None,
    "2.bytes_per_sector": None,
    "2.partitions": None,
}
VM_ICONS = {
    "0.id": "sample-vm-icon",
    "0.name": "Windows 11",
    "0.state": "running",
    "0.has_local_icon": True,
    "0.icon_hash": "c0ffee00c0ffee00",
    "1.id": "sample-vm-plain",
    "1.name": "Appliance",
    "1.state": "shut off",
    "1.has_local_icon": False,
    "1.icon_hash": None,
}
DOCKER_CONFIGURATION = {
    "0.id": "samplecapped",
    "0.name": "capped",
    "0.configured_memory_limit_bytes": 268435456,
    "0.compose_project": "media",
    "0.tailscale_enabled": False,
    "0.tailscale": None,
    "0.autostart": False,
    "0.managed_by": "compose",
    "0.is_orphaned": False,
    "1.id": "samplenocap",
    "1.name": "unlimited",
    "1.configured_memory_limit_bytes": 0,
    "1.networks.0.network": "alpha",
    "1.networks.0.network_id": "net-a",
    "1.networks.0.ip_address": "192.0.2.2",
    "1.networks.1.network": "zulu",
    "1.networks.1.ipv6_address": "2001:db8::2",
    "1.icon_url": "https://example.com/icons/unlimited.png",
    "1.has_local_icon": True,
    "1.icon_hash": "0123456789abcdef",
    "1.tailscale_enabled": True,
    "1.tailscale.online": True,
    "1.tailscale.version": "1.80.3",
    "1.tailscale.hostname": "unlimited",
    "1.tailscale.dns_name": "unlimited.tail12345.ts.net",
    "1.tailscale.relay": "nyc",
    "1.tailscale.tailscale_ips": ["100.64.0.10"],
    "1.tailscale.is_exit_node": False,
    "1.tailscale.web_ui_url": "https://unlimited.tail12345.ts.net",
    "1.tailscale.key_expiry": "2026-05-01T00:00:00Z",
    "1.tailscale.key_expiry_days": 120,
    "1.tailscale.key_expired": False,
    "1.tailscale.backend_state": "Running",
    "1.tailscale.needs_auth": False,
    "1.autostart": True,
    "1.auto_start_order": 1,
    "1.auto_start_wait": 15,
    "1.managed_by": "dockerman",
    "1.is_orphaned": False,
    "1.template_path": "/boot/config/plugins/dockerMan/templates-user/my-unlimited.xml",
    "1.web_ui_url": "http://198.51.100.2:8080",
    "1.support_url": "https://example.com/support",
    "1.project_url": "https://example.com/project",
    "1.registry_url": "https://example.com/registry",
    "1.shell": "bash",
    "2.id": "sampleunknown",
    "2.name": "unavailable",
    "2.configured_memory_limit_bytes": None,
    "2.tailscale_enabled": False,
    "2.autostart": False,
    "2.managed_by": "other",
    "2.is_orphaned": True,
}
DOCKER_NETWORKS = {
    "count": 3,
    "networks.0.id": "net-a",
    "networks.0.name": "alpha",
    "networks.0.driver": "bridge",
    "networks.0.internal": False,
    "networks.0.attachable": False,
    "networks.0.container_names": ["unlimited"],
    "networks.1.id": "net-z",
    "networks.1.name": "zulu",
    "networks.1.container_names": ["unlimited"],
    "networks.2.id": "net-u",
    "networks.2.name": "unavailable",
    "networks.2.membership_unavailable": True,
    "networks.2.container_names": [],
}

REST = {
    "disks-assignable": (
        "list_assignable_disks",
        (),
        {
            "count": 2,
            "disks.0.id": "WDC_WD120EFBX-68B0EN0_WD-WMC4N0123456",
            "disks.0.name": "dev1",
            "disks.0.device": "sde",
            "disks.0.model": "WDC WD120EFBX-68B0EN0",
            "disks.0.serial_number": "WD-WMC4N0123456",
            "disks.0.size_bytes": 12000138625024,
            "disks.0.interface_type": "sata",
            "disks.0.bytes_per_sector": 512,
            "disks.0.firmware_revision": "83.00A83",
            "disks.0.partitions.0.name": "sde1",
            "disks.0.partitions.0.fs_type": None,
            "disks.0.partitions.0.size_bytes": 12000137576448,
            "disks.0.partitions.0.part_type": "0fc63daf-8483-4772-8e79-3d69d8477de4",
            "disks.1.id": "Samsung_SSD_980_PRO_2TB_S5GXNX0R999999",
            "disks.1.name": "dev2",
            "disks.1.device": "nvme1n1",
            "disks.1.model": "Samsung SSD 980 PRO 2TB",
            "disks.1.serial_number": "S5GXNX0R999999",
            "disks.1.size_bytes": 2000398934016,
            "disks.1.interface_type": "nvme",
            "disks.1.bytes_per_sector": 4096,
            "disks.1.firmware_revision": "5B2QGXA7",
            "disks.1.partitions": None,
        },
    ),
    "disks-assignable-empty": (
        "list_assignable_disks",
        (),
        {
            "count": 0,
            "disks": [],
        },
    ),
    "disks-metadata": ("list_disks", (), DISKS_METADATA),
    "docker-configuration": ("list_containers", (), DOCKER_CONFIGURATION),
    "docker-networks": ("list_docker_networks", (), DOCKER_NETWORKS),
    "array-degraded": (
        "get_array_status",
        (),
        {
            "state": "STARTED",
            "parity_valid": False,
            "num_disks": 10,
            "num_data_disks": 8,
            "num_parity_disks": 2,
            "num_disabled_disks": 1,
            "num_invalid_disks": 1,
            "num_missing_disks": 1,
            "num_new_disks": 0,
            "num_mounted_disks": 7,
            "num_unmountable_disks": 1,
            "fs_state": "Started",
        },
    ),
    "array-slot-assign": (
        "assign_array_slot",
        ("disk1", "WDC_WD120EFBX-68B0EN0_ASSIGN1"),
        {
            "slot": "disk1",
            "idx": 1,
            "role": "data",
            "disk_id": "WDC_WD120EFBX-68B0EN0_ASSIGN1",
            "device": "sde",
            "timestamp": "2026-01-01T00:00:00Z",
        },
    ),
    "array-slot-unassign": (
        "unassign_array_slot",
        ("disk2",),
        {
            "slot": "disk2",
            "idx": 2,
            "role": "data",
            "disk_id": "",
            "device": "",
            "timestamp": "2026-01-01T00:00:00Z",
        },
    ),
    "auth-me-legacy": (
        "get_auth_me",
        (),
        {
            "id": None,
            "name": None,
            "role": "admin",
            "domains": [],
            "legacy": True,
        },
    ),
    "auth-me-managed": (
        "get_auth_me",
        (),
        {
            "id": "tok_0000000000000002",
            "name": "home-assistant",
            "role": "operator",
            "domains": ["docker", "vm"],
            "legacy": False,
        },
    ),
    "network-services": ("get_network_services", (), NETWORK),
    "legacy-network": ("get_network_services", (), NETWORK),
    "zfs-pools": ("list_zfs_pools", (), ZFS_LIST),
    "zfs-pool": (
        "get_zfs_pool",
        ("sample",),
        {
            "name": "sample",
            "corrupted_file_count": 1,
            "corrupted_file_paths": ["/mnt/sample/example.bin"],
        },
    ),
    "legacy-zfs": (
        "list_zfs_pools",
        (),
        {"0.corrupted_file_count": 3, "0.corrupted_file_paths": []},
    ),
    "ups-empty": (
        "get_ups_info",
        (),
        {"connected": False, "load_percent": None, "runtime_left_seconds": None},
    ),
    "ups-measurements": ("get_ups_info", (), UPS),
    "legacy-ups": ("get_ups_info", (), {"connected": True, "runtime_left_seconds": 0}),
    "nut-not-installed": (
        "get_nut_info",
        (),
        {"installed": False, "running": False, "statuses": None},
    ),
    "nut-stopped": (
        "get_nut_info",
        (),
        {"installed": True, "running": False, "statuses": None},
    ),
    "nut-running": ("get_nut_info", (), NUT),
    "notifications": (
        "list_notifications",
        (),
        NOTIFICATIONS | {f"overview.{k}": v for k, v in OVERVIEW.items()},
    ),
    "notifications-unread": ("list_unread_notifications", (), NOTIFICATIONS),
    "notifications-overview": ("get_notification_overview", (), OVERVIEW),
    "notifications-fallback": (
        "list_notifications",
        (),
        {"notifications": [], "overview.unread.total": 0},
    ),
    "notifications-collected-empty": (
        "list_notifications",
        (),
        {"notifications": None, "overview.unread.total": 0},
    ),
    "notifications-create-created": (
        "create_notification",
        (),
        {
            "created": True,
            "deduplicated": False,
            "id": "Disk_Alert_1767225600.notify",
            "existing_id": None,
            "message": "Notification created successfully",
        },
    ),
    "notifications-create-deduplicated": (
        "create_notification",
        (),
        {
            "created": False,
            "deduplicated": True,
            "id": None,
            "existing_id": "Disk_Alert_1767225600.notify",
            "message": "Duplicate unread notification already exists",
        },
    ),
    "notifications-archive-all": (
        "archive_all_notifications",
        (),
        {
            "message": "All notifications archived successfully",
            "affected_count": 2,
            "skipped_count": 0,
            "overview.unread.info": 0,
            "overview.unread.warning": 0,
            "overview.unread.alert": 1,
            "overview.unread.total": 1,
            "overview.archive.info": 2,
            "overview.archive.total": 2,
        },
    ),
    "notifications-unarchive-all": (
        "unarchive_all_notifications",
        (),
        {
            "message": "Processed 1 notification(s), skipped 1",
            "affected_count": 1,
            "skipped_count": 1,
            "overview.unread.warning": 2,
            "overview.unread.total": 2,
            "overview.archive.warning": 1,
            "overview.archive.total": 1,
        },
    ),
    "notifications-archive-batch": (
        "archive_notifications_batch",
        (["sample_unread.notify", "missing.notify"],),
        {
            "succeeded": 1,
            "failed": 1,
            "skipped": 0,
            "results.0.id": "sample_unread.notify",
            "results.0.status": "succeeded",
            "results.0.message": None,
            "results.1.id": "missing.notify",
            "results.1.status": "failed",
            "results.1.message": "notification not found",
            "overview.unread.total": 0,
            "overview.archive.warning": 1,
            "overview.archive.total": 1,
        },
    ),
    "notifications-unarchive-batch": (
        "unarchive_notifications_batch",
        (["sample_archived.notify", "live_copy.notify", "missing.notify"],),
        {
            "succeeded": 1,
            "failed": 1,
            "skipped": 1,
            "results.0.id": "sample_archived.notify",
            "results.0.status": "succeeded",
            "results.1.id": "live_copy.notify",
            "results.1.status": "skipped",
            "results.1.message": "notification already exists in unread",
            "results.2.id": "missing.notify",
            "results.2.status": "failed",
            "results.2.message": "archived notification not found",
            "overview.unread.total": 2,
            "overview.archive.total": 1,
        },
    ),
    "notifications-archive-purge": (
        "purge_archived_notifications",
        (),
        {
            "message": "Archived notifications purged successfully",
            "affected_count": 2,
            "skipped_count": 0,
            "overview.unread.alert": 1,
            "overview.unread.total": 1,
            "overview.archive.total": 0,
        },
    ),
    "notifications-warnings-and-alerts": (
        "get_warnings_and_alerts",
        (),
        {
            "count": 2,
            "total_unique": 2,
            "notifications.0.id": "alert_new.notify",
            "notifications.0.title": "Disk Temp",
            "notifications.0.subject": "Disk 1",
            "notifications.0.description": "High temperature",
            "notifications.0.importance": "alert",
            "notifications.0.link": "/Main",
            "notifications.0.type": "unread",
            "notifications.1.id": "warn_parity.notify",
            "notifications.1.title": "Parity",
            "notifications.1.subject": "Parity Check",
            "notifications.1.importance": "warning",
            "notifications.1.link": None,
        },
    ),
    "shares-empty": ("list_shares", (), []),
    "shares-usage": (
        "list_shares",
        (),
        {
            "0.storage_used_bytes": 60,
            "0.storage_total_bytes": 100,
            "0.storage_free_bytes": 40,
            "0.storage_usage_percent": 60,
            "0.used_bytes": 25,
            "1.used_bytes": 0,
            "2.used_bytes": None,
        },
    ),
    "legacy-shares": (
        "list_shares",
        (),
        {"0.storage_used_bytes": 40, "0.used_bytes": None},
    ),
    "source-health": (
        "get_diagnostics_self_test",
        (),
        {
            "overall_state": "unavailable",
            "degraded_subsystem_count": 2,
            "subsystems.0.state": "healthy",
            "subsystems.1.state": "unavailable",
            "subsystems.2.state": "disabled",
            "capabilities.items.2.state": "unknown",
        },
    ),
    "collector-status": (
        "get_collector",
        ("disk",),
        {
            "collector.name": "disk",
            "collector.interval_seconds": 30,
            "collector.status": "running",
        },
    ),
    "collector-status-list": (
        "get_collectors_status",
        (),
        {
            "mode": "dynamic",
            "collectors.0.name": "disk",
            "collectors.0.required": False,
            "collectors.0.publish_count": 2,
        },
    ),
    "flash-backup-create": (
        "backup_flash_drive",
        ("/mnt/user/backups/flash",),
        {
            "success": True,
            "filename": "tower-v7-2-0-boot-backup-20260101-000000.zip",
            "path": "/mnt/user/backups/flash/tower-v7-2-0-boot-backup-20260101-000000.zip",
            "size_bytes": 177,
            "sha256": "0000000000000000000000000000000000000000000000000000000000000000",
            "duration_ms": 0,
            "timestamp": "2026-01-01T00:00:00Z",
        },
    ),
    "system-boot-health": (
        "get_system_info",
        (),
        {
            "hostname": "tower",
            "version": "7.3.1",
            "agent_version": "2026.12.01",
            "safe_mode": True,
            "start_mode": "Normal",
            "config_valid": False,
            "config_error": "invalid",
        },
    ),
    "system-boot-health-omitted": (
        "get_system_info",
        (),
        {
            "hostname": "tower",
            "version": "7.3.1",
            "agent_version": "2026.12.01",
            "safe_mode": None,
            "start_mode": None,
            "config_valid": None,
            "config_error": None,
        },
    ),
    "system-cpu-telemetry": (
        "get_system_info",
        (),
        {
            "hostname": "tower",
            "cpu_usage_percent": 35.2,
            "cpu_breakdown.user": 25.4,
            "cpu_breakdown.nice": 0.2,
            "cpu_breakdown.system": 8.1,
            "cpu_breakdown.idle": 62.5,
            "cpu_breakdown.iowait": 2.3,
            "cpu_breakdown.irq": 0.1,
            "cpu_breakdown.softirq": 1.2,
            "cpu_breakdown.steal": 0.2,
            "cpu_breakdown.guest": 0.0,
            "cpu_packages.0.id": 0,
            "cpu_packages.0.name": "package-0",
            "cpu_packages.0.power_watts": 42.5,
            "cpu_packages.0.temp_celsius": 48.0,
            "cpu_packages.1.id": 1,
            "cpu_packages.1.name": "package-1",
            "cpu_packages.1.power_watts": 38.2,
            "cpu_packages.1.temp_celsius": 46.5,
            "cpu_power_watts": 80.7,
            "dram_power_watts": 6.4,
        },
    ),
    "system-boot-eligible": (
        "get_system_boot",
        (),
        {
            "device_type": "usb",
            "device": "sda1",
            "filesystem": "vfat",
            "boot_eligible": True,
            "enable_boot_transfer": True,
            "boot_size_default_mib": 16384,
            "array_stopped": True,
            "reserved_names": ["flash", "user", "boot", "disk0"],
            "booted_from_flash_with_internal_boot_setup": True,
            "candidate_drives.0.id": "Samsung_SSD_980_PRO_2TB_S5GXNX0R999999",
            "candidate_drives.0.name": "dev1",
            "candidate_drives.0.device": "nvme1n1",
            "candidate_drives.0.model": "Samsung SSD 980 PRO 2TB",
            "candidate_drives.0.serial_number": "S5GXNX0R999999",
            "candidate_drives.0.size_bytes": 2000398934016,
            "candidate_drives.0.interface_type": "nvme",
            "candidate_drives.0.eligible": True,
            "candidate_drives.1.device": "sde",
            "candidate_drives.1.eligible": False,
            "drive_warnings.0": (
                "nvme1n1: Drive has 1 existing partition (nvme1n1p1); "
                "existing data will be erased if used for internal boot"
            ),
        },
    ),
    "system-boot-legacy": (
        "get_system_boot",
        (),
        {
            "device_type": "usb",
            "device": "sda1",
            "filesystem": "vfat",
            "boot_eligible": None,
            "enable_boot_transfer": None,
            "boot_size_default_mib": None,
            "array_stopped": False,
            "reserved_names": None,
            "booted_from_flash_with_internal_boot_setup": False,
            "candidate_drives": [],
            "drive_warnings": None,
        },
    ),
    "hardware-pci": (
        "list_pci_devices",
        (),
        {
            "count": 3,
            "devices.0.address": "0000:00:00.0",
            "devices.0.vendor_id": "8086",
            "devices.0.device_id": "191f",
            "devices.0.class_code": "060000",
            "devices.0.vendor_name": "Intel Corporation",
            "devices.0.device_name": "Xeon Host Bridge",
            "devices.0.class_name": "Host bridge",
            "devices.0.iommu_group": 0,
            "devices.0.driver": None,
            "devices.0.vfio_bound": False,
            "devices.0.vfio_configured": False,
            "devices.1.address": "0000:01:00.0",
            "devices.1.iommu_group": 12,
            "devices.1.driver": "vfio-pci",
            "devices.1.vfio_bound": True,
            "devices.1.vfio_configured": True,
            "devices.2.address": "0000:01:00.1",
            "devices.2.driver": "snd_hda_intel",
            "devices.2.vfio_bound": False,
            "devices.2.vfio_configured": True,
        },
    ),
    "hardware-pci-vfio-only": (
        "list_pci_devices",
        (True,),
        {
            "count": 2,
            "devices.0.address": "0000:01:00.0",
            "devices.0.vfio_bound": True,
            "devices.0.vfio_configured": True,
            "devices.1.address": "0000:01:00.1",
            "devices.1.vfio_bound": False,
            "devices.1.vfio_configured": True,
        },
    ),
    "hardware-usb": (
        "list_usb_devices",
        (),
        {
            "count": 2,
            "devices.0.bus": 1,
            "devices.0.device": 1,
            "devices.0.vendor_id": "1d6b",
            "devices.0.product_id": "0002",
            "devices.0.manufacturer": "Linux Foundation",
            "devices.0.product": "2.0 root hub",
            "devices.0.description": "Linux Foundation 2.0 root hub",
            "devices.0.speed": "480",
            "devices.0.device_class": "09",
            "devices.0.max_power": "0mA",
            "devices.1.bus": 1,
            "devices.1.device": 2,
            "devices.1.vendor_id": "0781",
            "devices.1.product_id": "5567",
            "devices.1.manufacturer": "SanDisk",
            "devices.1.speed": "480",
            "devices.1.device_class": "00",
            "devices.1.max_power": "200mA",
        },
    ),
    "plugin-operations-empty": (
        "list_plugin_operations",
        (),
        {
            "operations": [],
            "total_count": 0,
            "timestamp": "2000-01-01T00:00:00Z",
        },
    ),
    "plugin-updates": (
        "check_plugin_updates",
        (),
        {
            "count": 1,
            "updates_available": 1,
            "total_count": 1,
            "plugins.0.name": "sample.plugin",
            "plugins.0.version": "2026.11.01",
            "plugins.0.enabled": True,
            "plugins.0.update_available": True,
            "plugins.0.latest_version": "2026.11.02",
            "plugins.0.update_status": "update_available",
        },
    ),
    "plugin-updates-pending": (
        "check_plugin_updates",
        (),
        {
            "plugins": None,
            "total_count": 0,
            "updates_available": 0,
            "update_count": 0,
        },
    ),
    "auth-tokens-list": (
        "list_auth_tokens",
        (),
        {
            "legacy_api_token_configured": True,
            "tokens.0.id": "tok_0000000000000001",
            "tokens.0.name": "admin-cli",
            "tokens.0.prefix": "uma_contract",
            "tokens.0.role": "admin",
            "tokens.0.domains": [],
            "tokens.0.revoked": False,
            "tokens.1.id": "tok_0000000000000002",
            "tokens.1.name": "home-assistant",
            "tokens.1.role": "operator",
            "tokens.1.domains": ["docker", "vm"],
            "tokens.1.expires_at": "2099-01-01T00:00:00Z",
            "tokens.1.last_used_at": "2026-01-01T00:00:00Z",
            "tokens.1.revoked": False,
            "tokens.2.id": "tok_0000000000000003",
            "tokens.2.name": "grafana",
            "tokens.2.role": "read_only",
            "tokens.2.domains": [],
            "tokens.2.revoked": False,
        },
    ),
    "auth-tokens-create": (
        "create_auth_token",
        ("automation-docker", "operator"),
        {
            "token": "uma_0000000000000000000000000000000000000000000",
            "id": "tok_0000000000000004",
            "name": "automation-docker",
            "prefix": "uma_00000000",
            "role": "operator",
            "domains": ["docker", "vm"],
            "created_at": "2026-01-01T00:00:00Z",
            "expires_at": "2099-01-01T00:00:00Z",
            "revoked": False,
        },
        {"domains": ["docker", "vm"], "expires_at": "2099-01-01T00:00:00Z"},
        {
            "name": "automation-docker",
            "role": "operator",
            "domains": ["docker", "vm"],
            "expires_at": "2099-01-01T00:00:00Z",
        },
    ),
    "auth-tokens-revoke": (
        "revoke_auth_token",
        ("tok_0000000000000002",),
        {
            "success": True,
            "message": "API token revoked successfully",
            "token.id": "tok_0000000000000002",
            "token.name": "home-assistant",
            "token.role": "operator",
            "token.domains": ["docker", "vm"],
            "token.revoked": True,
        },
    ),
    "mover-active-no-progress": (
        "get_mover_settings",
        (),
        {
            "active": True,
            "current_throughput_mbs": 0,
            "progress_total_bytes": None,
            "progress_remaining_bytes": None,
            "progress_moved_bytes": None,
            "progress_percent": None,
            "throughput_bytes_per_second": None,
            "eta_seconds": None,
            "status_source": "native",
        },
    ),
    "mover-active-progress": (
        "get_mover_settings",
        (),
        {
            "active": True,
            "current_throughput_mbs": 2.5,
            "progress_total_bytes": 20000000,
            "progress_remaining_bytes": 5000000,
            "progress_moved_bytes": 15000000,
            "progress_percent": 75,
            "throughput_bytes_per_second": 2500000,
            "eta_seconds": 2,
            "status_source": "native",
        },
    ),
    "mover-completed": (
        "get_mover_settings",
        (),
        {
            "active": False,
            "last_run_finish": "2026-01-02T03:04:05Z",
            "last_run_files_moved": 12,
            "last_run_bytes_moved": 20000000,
            "progress_percent": None,
            "status_source": "native",
        },
    ),
    "mover-empty": (
        "get_mover_settings",
        (),
        {
            "active": False,
            "last_run_files_moved": 0,
            "progress_total_bytes": None,
            "progress_percent": None,
            "status_source": None,
        },
    ),
    "mover-idle": (
        "get_mover_settings",
        (),
        {
            "active": False,
            "progress_total_bytes": None,
            "progress_percent": None,
            "status_source": "native",
        },
    ),
    "settings-ssh": (
        "get_ssh_settings",
        (),
        {
            "enabled": True,
            "running": True,
            "port": 22,
            "timestamp": "2026-01-01T00:00:00Z",
        },
    ),
    "settings-ssh-update": (
        "update_ssh_settings",
        (),
        {
            "enabled": True,
            "running": True,
            "port": 2222,
            "timestamp": "2026-01-01T00:00:00Z",
        },
        {"port": 2222},
        {"port": 2222},
    ),
    "settings-time": (
        "get_system_time",
        (),
        {
            "current_time": "2026-01-01T00:00:00Z",
            "time_zone": "UTC",
            "use_ntp": True,
            "ntp_running": True,
            "ntp_servers": ["pool.ntp.org", "", "", ""],
        },
    ),
    "settings-time-update": (
        "update_system_time",
        (),
        {
            "current_time": "2026-01-01T00:00:00Z",
            "time_zone": "America/New_York",
            "use_ntp": True,
            "ntp_running": True,
            "ntp_servers": ["time1.google.com", "time2.google.com", "", ""],
        },
        {
            "time_zone": "America/New_York",
            "use_ntp": True,
            "ntp_servers": ["time1.google.com", "time2.google.com", "", ""],
        },
        {
            "time_zone": "America/New_York",
            "use_ntp": True,
            "ntp_servers": ["time1.google.com", "time2.google.com", "", ""],
        },
    ),
    "settings-timezones": (
        "list_timezones",
        (),
        {
            "count": 2,
            "timezones.0.value": "UTC",
            "timezones.0.label": "(UTC+00:00) Coordinated Universal Time",
            "timezones.1.value": "America/New_York",
            "timezones.1.label": "(UTC-05:00) Eastern Time (US & Canada)",
        },
    ),
    "settings-ups": (
        "get_ups_config",
        (),
        {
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
        },
    ),
    "settings-ups-update": (
        "update_ups_config",
        (),
        {
            "enabled": True,
            "running": True,
            "ups_cable": "usb",
            "ups_type": "usb",
            "override_ups_capacity": None,
            "battery_level": 20,
            "minutes": 15,
            "timeout": 0,
            "kill_ups": True,
            "ups_name": "LabUPS",
            "model_name": "APC Back-UPS 1500",
        },
        {
            "override_ups_capacity": None,
            "battery_level": 20,
            "minutes": 15,
            "kill_ups": True,
        },
        {
            "override_ups_capacity": None,
            "battery_level": 20,
            "minutes": 15,
            "kill_ups": True,
        },
    ),
    "vm-icons": ("list_vms", (), VM_ICONS),
}
ERRORS = {
    "array-slot-parity-conflict": (
        "assign_array_slot",
        ("parity2", "WDC_WD160EDGZ-11B2DA0_PARITY2"),
        UnraidConflictError,
        409,
        'conflict: modifying parity slot "parity2" requires allow_parity=true',
    ),
    "auth-rbac-forbidden": (
        "start_container",
        ("abc123def456",),
        UnraidForbiddenError,
        403,
        "Forbidden: insufficient token permissions",
        "UNKNOWN_ERROR",
    ),
    "auth-tokens-revoke-last-admin": (
        "revoke_auth_token",
        ("tok_0000000000000001",),
        UnraidConflictError,
        409,
        "cannot revoke the last active admin token when no legacy API_TOKEN is configured",
    ),
    "disks-assignable-unavailable": (
        "list_assignable_disks",
        (),
        UnraidAPIError,
        503,
        "Assignable disks source unavailable",
    ),
    "flash-backup-conflict": (
        "backup_flash_drive",
        ("/mnt/user/backups/flash",),
        UnraidConflictError,
        409,
        "conflict: a flash backup is already in progress",
    ),
    "flash-backup-insufficient-storage": (
        "backup_flash_drive",
        ("/mnt/user/backups/flash",),
        UnraidInsufficientStorageError,
        507,
        "insufficient storage: destination has 4096 bytes available",
    ),
    "flash-backup-invalid-destination": (
        "backup_flash_drive",
        ("/mnt/user/../../etc",),
        UnraidValidationError,
        400,
        "invalid request: destination_dir must not contain path traversal segments",
    ),
    "network-services-error": (
        "get_network_services",
        (),
        UnraidAPIError,
        500,
        "Failed to get network services status",
        "UNKNOWN_ERROR",
    ),
    "notification-missing": (
        "get_notification",
        ("missing",),
        UnraidNotFoundError,
        404,
        "Notification not found",
        "UNKNOWN_ERROR",
    ),
    "plugin-operation-missing": (
        "get_plugin_operation",
        ("missing",),
        UnraidNotFoundError,
        404,
        "plugin operation not found",
        "operation_not_found",
    ),
    "zfs-pool-missing": (
        "get_zfs_pool",
        ("missing",),
        UnraidNotFoundError,
        404,
        "ZFS pool not found: missing",
        "UNKNOWN_ERROR",
    ),
}


REST_CALL_OPTIONS = {
    "notifications-create-created": (
        {
            "subject": "Disk 1",
            "importance": "alert",
            "title": "Disk Alert",
            "description": "High temperature",
            "link": "/Main",
            "if_unique": True,
        },
        {
            "title": "Disk Alert",
            "subject": "Disk 1",
            "description": "High temperature",
            "importance": "alert",
            "link": "/Main",
            "if_unique": True,
        },
    ),
    "notifications-create-deduplicated": (
        {
            "subject": "Disk 1",
            "importance": "alert",
            "title": "Disk Alert",
            "description": "High temperature",
            "link": "/Main",
            "if_unique": True,
        },
        {
            "title": "Disk Alert",
            "subject": "Disk 1",
            "description": "High temperature",
            "importance": "alert",
            "link": "/Main",
            "if_unique": True,
        },
    ),
    "notifications-archive-all": ({"importance": "info"}, None),
    "notifications-unarchive-all": ({"importance": "warning"}, None),
    "notifications-archive-batch": (
        {},
        {"ids": ["sample_unread.notify", "missing.notify"]},
    ),
    "notifications-unarchive-batch": (
        {},
        {"ids": ["sample_archived.notify", "live_copy.notify", "missing.notify"]},
    ),
    "notifications-archive-purge": ({}, None),
    "notifications-warnings-and-alerts": ({"limit": 10}, None),
}


@pytest.mark.parametrize("case", REST)
async def test_rest_contract(case):
    """Assert what the integration consumes from a real REST response."""
    entry = REST[case]
    method, args, expected = entry[0], entry[1], entry[2]
    if case in REST_CALL_OPTIONS:
        kwargs, expected_json = REST_CALL_OPTIONS[case]
        value = await request(
            case, method, *args, kwargs=kwargs, expected_json=expected_json
        )
    else:
        kwargs = entry[3] if len(entry) > 3 else None
        if len(entry) > 4:
            value = await request(
                case, method, *args, kwargs=kwargs, expected_json=entry[4]
            )
        else:
            value = await request(case, method, *args, kwargs=kwargs)
    if isinstance(expected, list):
        assert value == expected
    else:
        assert_values(value, expected)


@pytest.mark.parametrize("case", ERRORS)
async def test_error_contract(case):
    """Preserve the error response status and message."""
    entry = ERRORS[case]
    method, args, error, status, message = entry[:5]
    expected_code = entry[5] if len(entry) > 5 else "UNKNOWN_ERROR"
    with pytest.raises(error, match=message) as result:
        await request(case, method, *args)
    assert result.value.status_code == status
    assert result.value.error_code == expected_code


async def test_drift_is_detected():
    """A model accepting extra fields cannot mask producer contract drift."""
    data = json.loads(fixture("network-services"))
    assert_values(await request("network-services", "get_network_services"), NETWORK)
    syslog = data["syslog_server"]
    syslog["service_port"] = syslog.pop("port")
    result = await request(
        "network-services", "get_network_services", body=json.dumps(data).encode()
    )
    with pytest.raises(AssertionError, match=r"syslog\.port"):
        assert_values(result, NETWORK)

    assert_values(await request("zfs-pools", "list_zfs_pools"), ZFS_LIST)
    empty = await request("zfs-pools", "list_zfs_pools", body=b"{}")
    with pytest.raises(AssertionError):
        assert_values(empty, ZFS_LIST)
    with pytest.raises(ValidationError):
        await request("zfs-pools", "list_zfs_pools", body=b'{"wrong":true}')


async def test_malformed_error_body_reaches_aiohttp_text_fallback():
    """The byte-backed response uses aiohttp's real JSON and text methods."""
    with pytest.raises(UnraidAPIError, match="invalid JSON") as result:
        await request(
            "network-services-error", "get_network_services", body=b"invalid JSON"
        )
    assert result.value.status_code == 500
