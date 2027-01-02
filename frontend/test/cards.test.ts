import { describe, expect, it, vi } from "vitest";
import "../src/index";
import { UnraidServerCard } from "../src/server-card";
import { UnraidStorageCard, formatDiskName } from "../src/storage-card";
import {
  formatDataRate,
  formatDataSize,
  formatFriendlyDateTime,
  formatLinkSpeed,
  formatNumber,
  formatStateValue,
} from "../src/dashboard-cards-base";
import { UnraidSharesCard, formatShareName } from "../src/shares-card";
import { UnraidDockerCard } from "../src/docker-card";
import { UnraidUpsCard, formatRuntime } from "../src/ups-card";
import { UnraidVmCard } from "../src/vm-card";
import { UnraidDashboardCard } from "../src/dashboard-card";
import { UnraidNetworkCard } from "../src/network-card";
import { UnraidZfsCard } from "../src/zfs-card";
import { UnraidFansCard } from "../src/fans-card";
import { UnraidGpuCard } from "../src/gpu-card";
import { UnraidNotificationsCard } from "../src/notifications-card";
import { UnraidMaintenanceCard } from "../src/maintenance-card";
import { UnraidRemoteSharesCard } from "../src/remote-shares-card";
import { UnraidUnassignedDevicesCard } from "../src/unassigned-devices-card";
import {
  UnraidGpuCardEditor,
  UnraidNetworkCardEditor,
  UnraidServerCardEditor,
  UnraidSharesCardEditor,
} from "../src/dashboard-cards-editor";
import type { FrontendLocaleData, FullEntityRegistryEntry, HomeAssistant } from "../src/ha-types";

function createMockHass(): HomeAssistant {
  const hass: HomeAssistant = {
    states: {
      "sensor.cube_cpu_usage": {
        entity_id: "sensor.cube_cpu_usage",
        state: "15",
        attributes: {
          friendly_name: "CUBE CPU Usage",
          cpu_model: "Intel i7-8700K",
          cpu_cores: 6,
          cpu_threads: 12,
        },
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_ram_usage": {
        entity_id: "sensor.cube_ram_usage",
        state: "25",
        attributes: {
          friendly_name: "CUBE RAM Usage",
          used: "8 GiB",
          total: "32 GiB",
        },
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_array_usage": {
        entity_id: "sensor.cube_array_usage",
        state: "10",
        attributes: {
          friendly_name: "CUBE Array Usage",
          capacity_used: "4 TB",
          capacity_total: "40 TB",
          capacity_free: "36 TB",
        },
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_array_state": {
        entity_id: "sensor.cube_array_state",
        state: "Started",
        attributes: {},
        last_changed: "",
        last_updated: "",
      },
      "binary_sensor.cube_parity_valid": {
        entity_id: "binary_sensor.cube_parity_valid",
        state: "off",
        attributes: { friendly_name: "Cube Parity Valid" },
        last_changed: "",
        last_updated: "",
      },
      "binary_sensor.cube_parity_check_running": {
        entity_id: "binary_sensor.cube_parity_check_running",
        state: "off",
        attributes: { friendly_name: "Cube Parity Check Running", status: "completed" },
        last_changed: "",
        last_updated: "",
      },
      "binary_sensor.cube_parity_status": {
        entity_id: "binary_sensor.cube_parity_status",
        state: "off",
        attributes: { status: "completed" },
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_disk_disk1_usage": {
        entity_id: "sensor.cube_disk_disk1_usage",
        state: "12",
        attributes: {
          friendly_name: "Cube Disk disk1 usage",
          status: "DISK_OK",
          num_errors: 0,
          spin_state: "active",
        },
        last_changed: "",
        last_updated: "",
      },
      "binary_sensor.cube_disk_disk1_health": {
        entity_id: "binary_sensor.cube_disk_disk1_health",
        state: "off",
        attributes: { status: "DISK_OK" },
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_disk_disk1_temperature": {
        entity_id: "sensor.cube_disk_disk1_temperature",
        state: "32",
        attributes: {},
        last_changed: "",
        last_updated: "",
      },
      "switch.cube_disk_disk1_spin": {
        entity_id: "switch.cube_disk_disk1_spin",
        state: "on",
        attributes: {},
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_share_appdata_usage": {
        entity_id: "sensor.cube_share_appdata_usage",
        state: "9.7",
        attributes: {
          friendly_name: "Cube Share appdata usage",
          used: "46.6 GB",
          total: "480.6 GB",
          free: "434.0 GB",
          color: "yellow-on",
        },
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_share_media_usage": {
        entity_id: "sensor.cube_share_media_usage",
        state: "45.0",
        attributes: {
          friendly_name: "Cube Share media usage",
          used: "18.0 TB",
          total: "40.0 TB",
          free: "22.0 TB",
          color: "green-on",
        },
        last_changed: "",
        last_updated: "",
      },
      "switch.cube_docker_container_plex": {
        entity_id: "switch.cube_docker_container_plex",
        state: "on",
        attributes: { friendly_name: "plex" },
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_ups_battery": {
        entity_id: "sensor.cube_ups_battery",
        state: "100",
        attributes: {},
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_ups_load": {
        entity_id: "sensor.cube_ups_load",
        state: "15",
        attributes: {},
        last_changed: "",
        last_updated: "",
      },
      "switch.cube_virtual_machine_ha": {
        entity_id: "switch.cube_virtual_machine_ha",
        state: "on",
        attributes: { friendly_name: "Home Assistant" },
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_disk_flash_usage": {
        entity_id: "sensor.cube_disk_flash_usage",
        state: "8",
        attributes: {
          friendly_name: "Cube Disk flash usage",
          status: "DISK_OK",
          num_errors: 0,
          device: "sdb",
          fs_size: "31.4 GB",
          fs_used: "2.68 GB",
          fs_free: "28.7 GB",
        },
        last_changed: "",
        last_updated: "",
      },
      "binary_sensor.cube_disk_flash_health": {
        entity_id: "binary_sensor.cube_disk_flash_health",
        state: "off",
        attributes: { status: "DISK_OK" },
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_network_eth0_ip_address": {
        entity_id: "sensor.cube_network_eth0_ip_address",
        state: "192.168.20.21",
        attributes: {
          friendly_name: "Cube Network eth0 IP",
          mac_address: "00:11:22:33:44:55",
          mtu: 1500,
        },
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_network_eth0_speed": {
        entity_id: "sensor.cube_network_eth0_speed",
        state: "1000",
        attributes: { unit_of_measurement: "Mbps" },
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_network_eth0_rx_throughput": {
        entity_id: "sensor.cube_network_eth0_rx_throughput",
        state: "12.4",
        attributes: { total_received: "1.2 GB" },
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_network_eth0_tx_throughput": {
        entity_id: "sensor.cube_network_eth0_tx_throughput",
        state: "5.8",
        attributes: { total_sent: "650 MB" },
        last_changed: "",
        last_updated: "",
      },
      "binary_sensor.cube_network_eth0_link": {
        entity_id: "binary_sensor.cube_network_eth0_link",
        state: "on",
        attributes: {},
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_network_access": {
        entity_id: "sensor.cube_network_access",
        state: "http://192.168.20.21",
        attributes: {
          LAN_IPv4_ipv4: "http://192.168.20.21",
          FQDN_LAN_ipv4: "https://cube.myunraid.net",
        },
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_zfs_arc_hit_ratio": {
        entity_id: "sensor.cube_zfs_arc_hit_ratio",
        state: "95",
        attributes: { unit_of_measurement: "%" },
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_zfs_tank_usage": {
        entity_id: "sensor.cube_zfs_tank_usage",
        state: "42",
        attributes: {
          pool_name: "tank",
          total_size: "10 TB",
          used_size: "4.2 TB",
          free_space: "5.8 TB",
        },
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_zfs_tank_health": {
        entity_id: "sensor.cube_zfs_tank_health",
        state: "ONLINE",
        attributes: { pool_name: "tank", errors: 0 },
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_fan_1": {
        entity_id: "sensor.cube_fan_1",
        state: "1200",
        attributes: {
          friendly_name: "Fan 1 Speed",
          unit_of_measurement: "RPM",
          fan_id: 1,
        },
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_gpu_0_utilization": {
        entity_id: "sensor.cube_gpu_0_utilization",
        state: "45",
        attributes: {
          gpu_name: "NVIDIA RTX 3080",
          driver_version: "535.129.03",
        },
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_gpu_0_temperature": {
        entity_id: "sensor.cube_gpu_0_temperature",
        state: "55",
        attributes: {},
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_notifications_unread_alert": {
        entity_id: "sensor.cube_notifications_unread_alert",
        state: "0",
        attributes: {},
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_notifications_unread_warning": {
        entity_id: "sensor.cube_notifications_unread_warning",
        state: "1",
        attributes: {},
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_notifications_unread_info": {
        entity_id: "sensor.cube_notifications_unread_info",
        state: "2",
        attributes: {},
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_flash_usage": {
        entity_id: "sensor.cube_flash_usage",
        state: "15",
        attributes: {},
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_last_parity_check": {
        entity_id: "sensor.cube_last_parity_check",
        state: "Completed",
        attributes: { result: "Completed", errors: 0, duration: "8h 12m" },
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_remote_share_backup_usage": {
        entity_id: "sensor.cube_remote_share_backup_usage",
        state: "35",
        attributes: { friendly_name: "Remote Share backup usage", used: "350 GB", total: "1 TB" },
        last_changed: "",
        last_updated: "",
      },
      "binary_sensor.cube_remote_share_backup_mounted": {
        entity_id: "binary_sensor.cube_remote_share_backup_mounted",
        state: "on",
        attributes: {},
        last_changed: "",
        last_updated: "",
      },
      "sensor.cube_unassigned_device_dev1_size": {
        entity_id: "sensor.cube_unassigned_device_dev1_size",
        state: "2",
        attributes: { friendly_name: "Unassigned Device dev1 size", unit_of_measurement: "TB", filesystem: "exfat" },
        last_changed: "",
        last_updated: "",
      },
      "binary_sensor.cube_unassigned_device_dev1_mounted": {
        entity_id: "binary_sensor.cube_unassigned_device_dev1_mounted",
        state: "on",
        attributes: {},
        last_changed: "",
        last_updated: "",
      },
    },
    devices: {
      dev_1: {
        id: "dev_1",
        name: "CUBE",
        identifiers: [
          ["unraid_management_agent", "uuid-1234"],
          ["unraid", "uuid-1234"],
        ],
        model: "Fractal Node 304",
        sw_version: "6.12.10",
      },
    },
    entities: {},
    callService: async () => Promise.resolve(),
  };
  hass.entities = Object.fromEntries(Object.keys(hass.states).map((entity_id) => [entity_id, {
    entity_id, device_id: "dev_1", platform: "unraid_management_agent",
  }]));
  return hass;
}

// Existing rendering cases add telemetry after creating the fixture. Supply the
// registry evidence that a real Agent entity has, without replacing explicit
// ownership/device relationships in each case.
function withMockRegistry(hass: HomeAssistant): HomeAssistant {
  hass.entities ??= {};
  for (const entity_id of Object.keys(hass.states)) {
    hass.entities[entity_id] ??= { entity_id, device_id: "dev_1", platform: "unraid_management_agent" };
  }
  return hass;
}

function emptyFansHass(): HomeAssistant {
  const hass = createMockHass();
  for (const id of Object.keys(hass.states)) {
    if (id.includes("fan")) delete hass.states[id];
  }
  return hass;
}

// Full registry fixtures are independent of states and hass.entities.
function registeredFan(
  overrides: Partial<FullEntityRegistryEntry> = {},
): FullEntityRegistryEntry {
  return {
    entity_id: "sensor.renamed_cooling",
    unique_id: "entry_fan_nct6793_fan1",
    device_id: "dev_1",
    platform: "unraid_management_agent",
    config_entry_id: "entry",
    translation_key: "fan",
    disabled_by: "user",
    ...overrides,
  };
}

async function mountFansCard(hass: HomeAssistant): Promise<UnraidFansCard> {
  const card = new UnraidFansCard();
  card.setConfig({ type: "custom:unraid-management-agent-fans-card" });
  card.hass = hass;
  document.body.appendChild(card);
  await card.updateComplete;
  await card.updateComplete;
  return card;
}

describe("Unraid Custom Cards", () => {
  it("registers all cards in window.customCards", () => {
    expect(window.customCards).toBeDefined();
    const tags = window.customCards?.map((c) => c.type);
    expect(tags).toContain("unraid-management-agent-server-card");
    expect(tags).toContain("unraid-management-agent-storage-card");
    expect(tags).toContain("unraid-management-agent-shares-card");
    expect(tags).toContain("unraid-management-agent-docker-card");
    expect(tags).toContain("unraid-management-agent-ups-card");
    expect(tags).toContain("unraid-management-agent-vm-card");
    expect(tags).toContain("unraid-management-agent-network-card");
    expect(tags).toContain("unraid-management-agent-zfs-card");
    expect(tags).toContain("unraid-management-agent-fans-card");
    expect(tags).toContain("unraid-management-agent-gpu-card");
    expect(tags).toContain("unraid-management-agent-notifications-card");
    expect(tags).toContain("unraid-management-agent-maintenance-card");
    expect(tags).toContain("unraid-management-agent-remote-shares-card");
    expect(tags).toContain("unraid-management-agent-unassigned-devices-card");
    expect(tags).toContain("unraid-management-agent-dashboard-card");
  });

  it("formats disk and share names cleanly", () => {
    expect(formatDiskName("Cube Disk disk1 usage", "disk1")).toBe("Disk 1");
    expect(formatDiskName("Tower Disk cache usage", "cache")).toBe("Cache");
    expect(formatDiskName("Cube Disk parity health", "parity")).toBe("Parity");
    expect(formatDiskName("Cube Disk flash usage", "flash")).toBe("Flash (Boot)");
    expect(formatDiskName("disk_2", "disk_2")).toBe("Disk 2");

    expect(formatShareName("Cube Share appdata usage", "appdata")).toBe("appdata");
    expect(formatShareName("Cube Share appdata Storage Usage", "appdata")).toBe("appdata");
    expect(formatShareName("appdata Storage Usage", "appdata")).toBe("appdata");
    expect(formatShareName("Media Share", "media")).toBe("Media");
  });

  it("renders UnraidServerCard with mock hass data and formats numeric uptime", async () => {
    const card = new UnraidServerCard();
    card.setConfig({ type: "custom:unraid-management-agent-server-card" });
    const hass = createMockHass();
    hass.states["sensor.cube_uptime"] = {
      entity_id: "sensor.cube_uptime",
      state: "90000",
      attributes: {},
      last_changed: "",
      last_updated: "",
    };
    card.hass = withMockRegistry(hass);
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.getCardSize()).toBe(4);
    expect(card.getGridOptions()).toEqual({ columns: 12, min_columns: 6 });
    expect(card.shadowRoot?.innerHTML).toContain("CUBE");
    expect(card.shadowRoot?.innerHTML).toContain("CPU Load");
    expect(card.shadowRoot?.innerHTML).toContain("15%");
    expect(card.shadowRoot?.innerHTML).toContain("1d 1h");
    expect(card.shadowRoot?.innerHTML).toContain("192.168.20.21");
    expect(card.shadowRoot?.innerHTML).toContain("Boot Device");
    expect(card.shadowRoot?.innerHTML).toContain("Flash");
    document.body.removeChild(card);
  });

  it("dispatches hass-more-info event when clicking server rings and supports navigation", async () => {
    const card = new UnraidServerCard();
    card.setConfig({ type: "custom:unraid-management-agent-server-card" });
    card.hass = createMockHass();
    document.body.appendChild(card);
    await card.updateComplete;

    let moreInfoEvent: CustomEvent | null = null;
    card.addEventListener("hass-more-info", ((e: CustomEvent) => {
      moreInfoEvent = e;
    }) as EventListener);

    const cpuRing = card.shadowRoot?.querySelector(".ring-card") as HTMLElement;
    expect(cpuRing).not.toBeNull();
    cpuRing.click();

    expect(moreInfoEvent).not.toBeNull();
    expect((moreInfoEvent as any)?.detail?.entityId).toBe("sensor.cube_cpu_usage");

    // Test navigate helper on BaseUnraidCard
    let locationChanged = false;
    const locHandler = () => {
      locationChanged = true;
    };
    window.addEventListener("location-changed", locHandler);
    (card as any).navigate("/dashboard-unraid/storage");
    expect(locationChanged).toBe(true);
    window.removeEventListener("location-changed", locHandler);

    document.body.removeChild(card);
  });

  it("renders UnraidStorageCard with clean disk names and Healthy badge", async () => {
    const card = new UnraidStorageCard();
    card.setConfig({ type: "custom:unraid-management-agent-storage-card" });
    card.hass = createMockHass();
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("Storage Array &amp; Disks");
    expect(card.shadowRoot?.innerHTML).toContain("Disk 1");
    expect(card.shadowRoot?.innerHTML).toContain("Flash (Boot)");
    expect(card.shadowRoot?.innerHTML).toContain("Healthy");
    expect(card.shadowRoot?.innerHTML).toContain("Active");
    expect(card.shadowRoot?.innerHTML).toContain("32°C");
    expect(card.shadowRoot?.innerHTML).toContain("Parity Valid");
    expect(card.shadowRoot?.innerHTML).toContain("Parity Status: Valid");
    document.body.removeChild(card);
  });

  it("renders UnraidStorageCard with Parity Valid when progress is 100 and check is not running", async () => {
    const card = new UnraidStorageCard();
    card.setConfig({ type: "custom:unraid-management-agent-storage-card" });
    const mockHass = createMockHass();
    mockHass.states["sensor.cube_parity_progress"] = {
      entity_id: "sensor.cube_parity_progress",
      state: "100",
      attributes: {},
      last_changed: "",
      last_updated: "",
    };
    mockHass.states["switch.cube_parity_check"] = {
      entity_id: "switch.cube_parity_check",
      state: "off",
      attributes: {},
      last_changed: "",
      last_updated: "",
    };
    card.hass = withMockRegistry(mockHass);
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("Parity Valid");
    expect(card.shadowRoot?.innerHTML).toContain("Parity Status: Valid");
    expect(card.shadowRoot?.innerHTML).not.toContain("Parity Check In Progress");
    expect(card.shadowRoot?.innerHTML).not.toContain("Parity Check Needed");
    expect(card.shadowRoot?.innerHTML).toContain("Check Now");
    document.body.removeChild(card);
  });

  it("renders UnraidStorageCard with Parity Check Needed when validity sensor is on", async () => {
    const card = new UnraidStorageCard();
    card.setConfig({ type: "custom:unraid-management-agent-storage-card" });
    const mockHass = createMockHass();
    mockHass.states["binary_sensor.cube_parity_valid"] = {
      entity_id: "binary_sensor.cube_parity_valid",
      state: "on",
      attributes: { friendly_name: "Cube Parity Valid" },
      last_changed: "",
      last_updated: "",
    };
    mockHass.states["sensor.cube_last_parity_check_errors"] = {
      entity_id: "sensor.cube_last_parity_check_errors",
      state: "5",
      attributes: {},
      last_changed: "",
      last_updated: "",
    };
    card.hass = withMockRegistry(mockHass);
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("Parity Check Needed");
    expect(card.shadowRoot?.innerHTML).toContain("Parity Status: Check Needed");
    expect(card.shadowRoot?.innerHTML).toContain("5 errors");
    document.body.removeChild(card);
  });

  it("renders UnraidStorageCard with check in progress at 0% and Cancel button", async () => {
    const card = new UnraidStorageCard();
    card.setConfig({ type: "custom:unraid-management-agent-storage-card" });
    const mockHass = createMockHass();
    mockHass.states["binary_sensor.cube_parity_check_running"] = {
      entity_id: "binary_sensor.cube_parity_check_running",
      state: "on",
      attributes: { friendly_name: "Cube Parity Check Running", status: "running" },
      last_changed: "",
      last_updated: "",
    };
    mockHass.states["sensor.cube_parity_progress"] = {
      entity_id: "sensor.cube_parity_progress",
      state: "0",
      attributes: {},
      last_changed: "",
      last_updated: "",
    };
    mockHass.states["switch.cube_parity_check"] = {
      entity_id: "switch.cube_parity_check",
      state: "on",
      attributes: {},
      last_changed: "",
      last_updated: "",
    };
    card.hass = withMockRegistry(mockHass);
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("Parity Check In Progress (0%)");
    expect(card.shadowRoot?.innerHTML).toContain("Cancel");
    document.body.removeChild(card);
  });

  it("renders UnraidStorageCard with Parity Check Paused", async () => {
    const card = new UnraidStorageCard();
    card.setConfig({ type: "custom:unraid-management-agent-storage-card" });
    const mockHass = createMockHass();
    mockHass.states["binary_sensor.cube_parity_check_running"] = {
      entity_id: "binary_sensor.cube_parity_check_running",
      state: "on",
      attributes: { friendly_name: "Cube Parity Check Running", status: "paused" },
      last_changed: "",
      last_updated: "",
    };
    mockHass.states["sensor.cube_parity_progress"] = {
      entity_id: "sensor.cube_parity_progress",
      state: "42",
      attributes: {},
      last_changed: "",
      last_updated: "",
    };
    card.hass = withMockRegistry(mockHass);
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("Parity Check Paused (42%)");
    document.body.removeChild(card);
  });

  it("renders UnraidStorageCard with Parity Status Unknown when validity is unknown or unavailable", async () => {
    const card = new UnraidStorageCard();
    card.setConfig({ type: "custom:unraid-management-agent-storage-card" });
    const mockHass = createMockHass();
    mockHass.states["binary_sensor.cube_parity_valid"] = {
      entity_id: "binary_sensor.cube_parity_valid",
      state: "unknown",
      attributes: {},
      last_changed: "",
      last_updated: "",
    };
    delete mockHass.states["binary_sensor.cube_parity_status"];
    card.hass = withMockRegistry(mockHass);
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("Parity Status Unknown");
    expect(card.shadowRoot?.innerHTML).toContain("Parity Status: Unknown");
    expect(card.shadowRoot?.innerHTML).not.toContain("Parity Check Needed");
    document.body.removeChild(card);
  });

  it("renders UnraidStorageCard using legacy sensor fallback when dedicated entities are absent", async () => {
    const card = new UnraidStorageCard();
    card.setConfig({ type: "custom:unraid-management-agent-storage-card" });
    const mockHass = createMockHass();
    delete mockHass.states["binary_sensor.cube_parity_valid"];
    delete mockHass.states["binary_sensor.cube_parity_check_running"];

    // Legacy off -> Parity Valid
    mockHass.states["binary_sensor.cube_parity_status"] = {
      entity_id: "binary_sensor.cube_parity_status",
      state: "off",
      attributes: { status: "completed" },
      last_changed: "",
      last_updated: "",
    };
    card.hass = withMockRegistry(mockHass);
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("Parity Valid");
    expect(card.shadowRoot?.innerHTML).toContain("Parity Status: Valid");

    // Legacy on with status running -> In Progress
    mockHass.states["binary_sensor.cube_parity_status"] = {
      entity_id: "binary_sensor.cube_parity_status",
      state: "on",
      attributes: { status: "running" },
      last_changed: "",
      last_updated: "",
    };
    mockHass.states["sensor.cube_parity_progress"] = {
      entity_id: "sensor.cube_parity_progress",
      state: "65",
      attributes: {},
      last_changed: "",
      last_updated: "",
    };
    card.hass = withMockRegistry({ ...mockHass });
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("Parity Check In Progress (65%)");
    document.body.removeChild(card);
  });

  it("does not render unknown last check date text", async () => {
    const card = new UnraidStorageCard();
    card.setConfig({ type: "custom:unraid-management-agent-storage-card" });
    const mockHass = createMockHass();
    mockHass.states["sensor.cube_last_parity_check_date"] = {
      entity_id: "sensor.cube_last_parity_check_date",
      state: "unknown",
      attributes: {},
      last_changed: "",
      last_updated: "",
    };
    card.hass = withMockRegistry(mockHass);
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).not.toContain("Last check: unknown");
    expect(card.shadowRoot?.innerHTML).toContain("Parity healthy");
    document.body.removeChild(card);
  });

  it("renders UnraidSharesCard and handles protection states", async () => {
    const card = new UnraidSharesCard();
    card.setConfig({ type: "custom:unraid-management-agent-shares-card" });
    card.hass = createMockHass();
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("User Shares");
    expect(card.shadowRoot?.innerHTML).toContain("appdata");
    expect(card.shadowRoot?.innerHTML).toContain("media");
    expect(card.shadowRoot?.innerHTML).toContain("Protected");
    expect(card.shadowRoot?.innerHTML).toContain("46.6 GB");
    expect(card.shadowRoot?.innerHTML).toContain("480.6 GB");
    const storageLines = Array.from(card.shadowRoot!.querySelectorAll(".storage-usage"));
    expect(storageLines.map((line) => line.textContent?.trim())).toEqual([
      "Storage: 46.6 GB / 480.6 GB • 434.0 GB free",
      "Storage: 350 GB / 1 TB",
      "Storage: 18.0 TB / 40.0 TB • 22.0 TB free",
    ]);
    expect(card.shadowRoot?.querySelector(".share-data")).toBeNull();
    document.body.removeChild(card);
  });

  it.each([undefined, "0.0 B", "2.0 GB"])(
    "separates measured share data (%s) from storage usage",
    async (usedSize) => {
      const card = new UnraidSharesCard();
      card.setConfig({ type: "custom:unraid-management-agent-shares-card" });
      const hass = createMockHass();
      const share = hass.states["sensor.cube_share_appdata_usage"]!;
      share.attributes = {
        friendly_name: "Cube Share appdata Storage Usage",
        storage_used: "100.0 GB",
        storage_total: "500.0 GB",
        storage_free: "400.0 GB",
        // Conflicting legacy aliases must never override canonical counters.
        total_size: "999.0 GB",
        free_size: "888.0 GB",
        ...(usedSize === undefined ? {} : { used_size: usedSize }),
      };
      card.hass = hass;
      document.body.appendChild(card);
      await card.updateComplete;
      const row = card.shadowRoot!.querySelector(".list-row")!;
      expect(row.querySelector(".storage-usage")?.textContent?.trim()).toBe(
        "Storage: 100.0 GB / 500.0 GB • 400.0 GB free"
      );
      expect(row.querySelector("[title='Storage usage']")).not.toBeNull();
      if (usedSize === undefined) {
        expect(row.querySelector(".share-data")).toBeNull();
      } else {
        expect(row.querySelector(".share-data")?.textContent?.trim()).toBe(
          `Share data: ${usedSize}`
        );
      }
      expect(row.textContent).not.toContain("999.0 GB");
      expect(row.textContent).not.toContain("Storage Usage");
      document.body.removeChild(card);
    }
  );

  it("shows measured share data when storage capacity is unknown", async () => {
    const card = new UnraidSharesCard();
    card.setConfig({ type: "custom:unraid-management-agent-shares-card" });
    const hass = createMockHass();
    hass.states["sensor.cube_share_appdata_usage"]!.attributes = {
      storage_used: null,
      storage_total: null,
      storage_free: null,
      used_size: "2.0 GB",
      // Do not fall back to stale legacy storage attributes.
      total_size: "999.0 GB",
    };
    card.hass = hass;
    document.body.appendChild(card);
    await card.updateComplete;
    const row = card.shadowRoot!.querySelector(".list-row")!;
    expect(row.querySelector(".share-data")?.textContent?.trim()).toBe("Share data: 2.0 GB");
    expect(row.querySelector(".storage-usage")).toBeNull();
    document.body.removeChild(card);
  });

  it("renders UnraidDockerCard and container list excluding autostart switches", async () => {
    const card = new UnraidDockerCard();
    card.setConfig({ type: "custom:unraid-management-agent-docker-card", view_mode: "list" });
    const hass = createMockHass();
    hass.states["switch.cube_docker_container_autostart_plex"] = {
      entity_id: "switch.cube_docker_container_autostart_plex",
      state: "on",
      attributes: { friendly_name: "plex Autostart" },
      last_changed: "",
      last_updated: "",
    };
    card.hass = withMockRegistry(hass);
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("Docker Containers");
    expect(card.shadowRoot?.innerHTML).toContain("plex");
    expect(card.shadowRoot?.innerHTML).not.toContain("plex Autostart");
    document.body.removeChild(card);
  });

  it("renders Docker 7.x Tailscale, orphan, health, and autostart badges when present", async () => {
    const card = new UnraidDockerCard();
    card.setConfig({ type: "custom:unraid-management-agent-docker-card", view_mode: "list" });
    const hass = createMockHass();
    hass.states["switch.cube_docker_container_plex"] = {
      entity_id: "switch.cube_docker_container_plex",
      state: "on",
      attributes: {
        friendly_name: "plex",
        tailscale_enabled: true,
        tailscale_online: true,
        tailscale_needs_auth: false,
        tailscale_key_expired: false,
        is_orphaned: true,
        health: { status: "unhealthy", failing_streak: 3 },
        auto_start_order: 1,
        auto_start_wait: 15,
      },
      last_changed: "",
      last_updated: "",
    };
    hass.states["binary_sensor.cube_container_plex_tailscale_attention"] = {
      entity_id: "binary_sensor.cube_container_plex_tailscale_attention",
      state: "on",
      attributes: {
        friendly_name: "Container plex Tailscale Attention",
        needs_auth: true,
        online: false,
      },
      last_changed: "",
      last_updated: "",
    };
    const withReg = withMockRegistry(hass);
    withReg.entities!["binary_sensor.cube_container_plex_tailscale_attention"] = {
      entity_id: "binary_sensor.cube_container_plex_tailscale_attention",
      platform: "unraid_management_agent",
      device_id: "dev_1",
      translation_key: "container_tailscale_attention",
    };
    card.hass = withReg;
    document.body.appendChild(card);
    await card.updateComplete;

    const listText = card.shadowRoot?.textContent ?? "";
    expect(listText).toContain("Unhealthy");
    expect(listText).toContain("TS Auth");
    expect(listText).toContain("Orphaned");
    expect(listText).toContain("#1 · 15s");
    expect(listText).toContain("1 Tailscale");

    // Switch to grid view and verify compact badges render too
    card._viewMode = "grid";
    await card.updateComplete;
    const gridText = card.shadowRoot?.textContent ?? "";
    expect(gridText).toContain("TS Auth");
    expect(gridText).toContain("Orphan");
    expect(gridText).toContain("#1 · 15s");

    // Healthy Tailscale container with no attention renders online Tailscale badge
    withReg.states["binary_sensor.cube_container_plex_tailscale_attention"] = {
      ...withReg.states["binary_sensor.cube_container_plex_tailscale_attention"]!,
      state: "off",
      attributes: { online: true, needs_auth: false, key_expired: false },
    };
    withReg.states["switch.cube_docker_container_plex"] = {
      ...withReg.states["switch.cube_docker_container_plex"]!,
      attributes: {
        friendly_name: "plex",
        tailscale_enabled: true,
        tailscale_online: true,
        health: { status: "healthy", failing_streak: 0 },
      },
    };
    card.hass = { ...withReg };
    card._viewMode = "list";
    await card.updateComplete;
    const healthyText = card.shadowRoot?.textContent ?? "";
    expect(healthyText).toContain("Healthy");
    expect(healthyText).toContain("Tailscale");
    expect(healthyText).not.toContain("TS Auth");
    expect(healthyText).not.toContain("Orphaned");

    document.body.removeChild(card);
  });

  it("correctly formats UPS runtime for duration strings and numeric values", () => {
    expect(formatRuntime("1 hour 41 minutes")).toBe("1 hour 41 minutes");
    expect(formatRuntime("1 hour 41 minutes min")).toBe("1 hour 41 minutes");
    expect(formatRuntime("45 minutes min")).toBe("45 minutes");
    expect(formatRuntime("101")).toBe("1 hour 41 minutes");
    expect(formatRuntime("60")).toBe("1 hour");
    expect(formatRuntime("1")).toBe("1 minute");
    expect(formatRuntime("45")).toBe("45 minutes");
    expect(formatRuntime("3600", { unit_of_measurement: "s" })).toBe("1 hour");
    expect(formatRuntime("unavailable")).toBeNull();
    expect(formatRuntime("unknown")).toBeNull();
    expect(formatRuntime(null)).toBeNull();
  });

  it("renders UnraidUpsCard with battery, load, and properly formatted runtime", async () => {
    const card = new UnraidUpsCard();
    card.setConfig({ type: "custom:unraid-management-agent-ups-card" });
    const hass = createMockHass();
    hass.states["sensor.cube_ups_runtime"] = {
      entity_id: "sensor.cube_ups_runtime",
      state: "1 hour 41 minutes",
      attributes: {},
      last_changed: "",
      last_updated: "",
    };
    card.hass = withMockRegistry(hass);
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("UPS Power &amp; Battery");
    expect(card.shadowRoot?.innerHTML).toContain("100%");
    expect(card.shadowRoot?.innerHTML).toContain("1 hour 41 minutes");
    expect(card.shadowRoot?.innerHTML).not.toContain("1 hour 41 minutes min");
    document.body.removeChild(card);
  });

  it("renders UnraidVmCard with virtual machines", async () => {
    const card = new UnraidVmCard();
    card.setConfig({ type: "custom:unraid-management-agent-vm-card" });
    card.hass = createMockHass();
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("Virtual Machines");
    expect(card.shadowRoot?.innerHTML).toContain("Home Assistant");
    document.body.removeChild(card);
  });

  it("renders UnraidVmCard with VMs on child devices of the VMs device", async () => {
    const card = new UnraidVmCard();
    card.setConfig({ type: "custom:unraid-management-agent-vm-card" });
    const hass = createMockHass();
    hass.devices = {
      ...hass.devices,
      vms: {
        id: "vms",
        name: "CUBE VMs",
        identifiers: [["unraid_management_agent", "uuid-1234_vms"]],
        via_device_id: "dev_1",
      },
      win10: {
        id: "win10",
        name: "Windows 10",
        identifiers: [["unraid_management_agent", "uuid-1234_vm_win10"]],
        parent_device_id: "vms",
      },
      other: {
        id: "other",
        name: "OTHER",
        identifiers: [["unraid_management_agent", "uuid-9999"]],
      },
      other_vms: {
        id: "other_vms",
        name: "OTHER VMs",
        identifiers: [["unraid_management_agent", "uuid-9999_vms"]],
        via_device_id: "other",
      },
      other_vm: {
        id: "other_vm",
        name: "Gaming",
        identifiers: [["unraid_management_agent", "uuid-9999_vm_gaming"]],
        parent_device_id: "other_vms",
      },
      // Another integration's devices linked to the server
      foreign: {
        id: "foreign",
        name: "Hypervisor",
        identifiers: [["other_integration", "hypervisor"]],
        via_device_id: "dev_1",
      },
      foreign_child: {
        id: "foreign_child",
        name: "Guest",
        identifiers: [["other_integration", "guest"]],
        parent_device_id: "dev_1",
      },
    };
    // Entity IDs of VMs added under the VMs device have no "_vm_" in them
    // Only those on the server's devices count: not one without a device,
    // nor one on another server's or another integration's device
    const vmSwitches: Array<[string, string | null, string]> = [
      ["switch.cube_vms_windows_10_power", "win10", "Windows 10 Power"],
      ["switch.other_vms_gaming_power", "other_vm", "Gaming Power"],
      ["switch.other_kiosk_power", "other", "Kiosk Power"],
      ["switch.orphan_power", null, "Orphan Power"],
      ["switch.hypervisor_power", "foreign", "Hypervisor Power"],
      ["switch.guest_power", "foreign_child", "Guest Power"],
    ];
    for (const [entityId, deviceId, name] of vmSwitches) {
      hass.states[entityId] = {
        entity_id: entityId,
        state: "on",
        attributes: { friendly_name: name },
        last_changed: "",
        last_updated: "",
      };
      hass.entities![entityId] = {
        entity_id: entityId,
        device_id: deviceId,
        platform: "unraid_management_agent",
        translation_key: "vm_power",
      };
    }
    card.hass = withMockRegistry(hass);
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("Windows 10 Power");
    expect(card.shadowRoot?.innerHTML).not.toContain("Gaming Power");
    expect(card.shadowRoot?.innerHTML).not.toContain("Kiosk Power");
    expect(card.shadowRoot?.innerHTML).not.toContain("Orphan Power");
    expect(card.shadowRoot?.innerHTML).not.toContain("Hypervisor Power");
    expect(card.shadowRoot?.innerHTML).not.toContain("Guest Power");
    document.body.removeChild(card);
  });

  it("finds Container Updates Available on the Docker device", async () => {
    const card = new UnraidMaintenanceCard();
    card.setConfig({ type: "custom:unraid-management-agent-maintenance-card" });
    const hass = createMockHass();
    hass.devices = {
      ...hass.devices,
      docker: {
        id: "docker",
        name: "CUBE Docker",
        identifiers: [["unraid_management_agent", "uuid-1234_docker"]],
        via_device_id: "dev_1",
      },
    };
    const entityId = "binary_sensor.renamed_updates";
    hass.states[entityId] = {
      entity_id: entityId,
      state: "on",
      attributes: { friendly_name: "Updates", updates_available: 3 },
      last_changed: "",
      last_updated: "",
    };
    hass.entities![entityId] = {
      entity_id: entityId,
      device_id: "docker",
      platform: "unraid_management_agent",
      translation_key: "container_updates_available",
    };
    card.hass = withMockRegistry(hass);
    document.body.appendChild(card);
    await card.updateComplete;
    const found = (
      card as unknown as {
        getEntity: (key: string) => { entity_id: string } | undefined;
      }
    ).getEntity("container_updates_available");
    expect(found?.entity_id).toBe(entityId);
    document.body.removeChild(card);
  });

  it("prefers an entity on the server device over one on the Docker device", async () => {
    const card = new UnraidMaintenanceCard();
    card.setConfig({ type: "custom:unraid-management-agent-maintenance-card" });
    const hass = createMockHass();
    hass.devices = {
      ...hass.devices,
      docker: {
        id: "docker",
        name: "CUBE Docker",
        identifiers: [["unraid_management_agent", "uuid-1234_docker"]],
        via_device_id: "dev_1",
      },
    };
    // The Docker device's entity comes first in the registry
    const entities: Array<[string, string]> = [
      ["binary_sensor.docker_updates", "docker"],
      ["binary_sensor.server_updates", "dev_1"],
    ];
    for (const [entityId, deviceId] of entities) {
      hass.states[entityId] = {
        entity_id: entityId,
        state: "on",
        attributes: { friendly_name: "Updates", updates_available: 3 },
        last_changed: "",
        last_updated: "",
      };
      hass.entities![entityId] = {
        entity_id: entityId,
        device_id: deviceId,
        platform: "unraid_management_agent",
        translation_key: "container_updates_available",
      };
    }
    card.hass = withMockRegistry(hass);
    document.body.appendChild(card);
    await card.updateComplete;
    const found = (
      card as unknown as {
        getEntity: (key: string) => { entity_id: string } | undefined;
      }
    ).getEntity("container_updates_available");
    expect(found?.entity_id).toBe("binary_sensor.server_updates");
    document.body.removeChild(card);
  });

  it("renders UnraidDashboardCard with tabs", async () => {
    const card = new UnraidDashboardCard();
    card.setConfig({ type: "custom:unraid-management-agent-dashboard-card" });
    card.hass = createMockHass();
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("Unraid Management Agent");
    expect(card.shadowRoot?.innerHTML).toContain("Shares");
    document.body.removeChild(card);
  });

  it("renders UnraidServerCardEditor and updates config", async () => {
    const editor = new UnraidServerCardEditor();
    editor.setConfig({ type: "custom:unraid-management-agent-server-card", title: "My Tower" });
    editor.hass = createMockHass();
    document.body.appendChild(editor);
    await editor.updateComplete;

    const form = editor.shadowRoot?.querySelector("ha-form") as any;
    expect(form.computeLabel({ name: "server" })).toBe("Unraid Management Agent server");
    expect(form.schema.find((field: any) => field.name === "title").selector).toEqual({ text: {} });
    document.body.removeChild(editor);
  });

  it("does not offer the Docker and VMs devices or their children as servers", async () => {
    const hass = createMockHass();
    // Listed before the server: the Docker device links to it, containers and
    // VMs are child devices of the Docker and VMs devices
    hass.devices = {
      docker: {
        id: "docker",
        name: "CUBE Docker",
        identifiers: [["unraid_management_agent", "uuid-1234_docker"]],
        via_device_id: "dev_1",
      },
      plex: {
        id: "plex",
        name: "plex",
        identifiers: [["unraid_management_agent", "uuid-1234_container_plex"]],
        parent_device_id: "docker",
      },
      ...hass.devices,
    };
    const editor = new UnraidServerCardEditor();
    editor.setConfig({ type: "custom:unraid-management-agent-server-card" });
    editor.hass = hass;
    document.body.appendChild(editor);
    await editor.updateComplete;
    const form = editor.shadowRoot?.querySelector("ha-form") as any;
    const options = form.schema[0].selector.select.options;
    expect(options.map((o: any) => o.value)).toEqual(["", "dev_1"]);
    document.body.removeChild(editor);

    const card = new UnraidServerCard();
    card.setConfig({ type: "custom:unraid-management-agent-server-card" });
    card.hass = withMockRegistry(hass);
    document.body.appendChild(card);
    await card.updateComplete;
    expect(card.shadowRoot?.innerHTML).toContain("CUBE");
    expect(card.shadowRoot?.innerHTML).not.toContain("CUBE Docker");
    document.body.removeChild(card);
  });

  it("renders UnraidSharesCardEditor", async () => {
    const editor = new UnraidSharesCardEditor();
    editor.setConfig({ type: "custom:unraid-management-agent-shares-card", title: "My Shares" });
    editor.hass = createMockHass();
    document.body.appendChild(editor);
    await editor.updateComplete;

    const form = editor.shadowRoot?.querySelector("ha-form") as any;
    expect(form.computeLabel({ name: "server" })).toBe("Unraid Management Agent server");
    expect(form.schema.find((field: any) => field.name === "title").selector).toEqual({ text: {} });
    document.body.removeChild(editor);
  });

  it("renders UnraidServerCard with ISO timestamp uptime", async () => {
    const card = new UnraidServerCard();
    card.setConfig({ type: "custom:unraid-management-agent-server-card" });
    const hass = createMockHass();
    const threeHoursAgo = new Date(Date.now() - 3 * 3600 * 1000 - 15 * 60 * 1000).toISOString();
    hass.states["sensor.cube_up_since"] = {
      entity_id: "sensor.cube_up_since",
      state: threeHoursAgo,
      attributes: { friendly_name: "Cube Up since" },
      last_changed: "",
      last_updated: "",
    };
    card.hass = withMockRegistry(hass);
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("3h 15m");
    document.body.removeChild(card);
  });

  it("renders UnraidNetworkCard with interface list and traffic metrics", async () => {
    const card = new UnraidNetworkCard();
    card.setConfig({ type: "custom:unraid-management-agent-network-card" });
    card.hass = createMockHass();
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("Network");
    expect(card.shadowRoot?.innerHTML).toContain("eth0");
    expect(card.shadowRoot?.innerHTML).toContain("192.168.20.21");
    expect(card.shadowRoot?.innerHTML).toContain("1 Gbps");
    expect(card.shadowRoot?.innerHTML).toContain("12.40 MB/s");
    expect(card.shadowRoot?.innerHTML).toContain("5.80 MB/s");
    expect(card.shadowRoot?.innerHTML).toContain("1 Connected");
    document.body.removeChild(card);
  });

  it("handles shares with missing color attribute and clamps usage percentage", async () => {
    const card = new UnraidSharesCard();
    card.setConfig({ type: "custom:unraid-management-agent-shares-card" });
    const hass = createMockHass();
    // Add a share with missing color and >100% usage
    hass.states["sensor.cube_share_unprotected_usage"] = {
      entity_id: "sensor.cube_share_unprotected_usage",
      state: "105.0",
      attributes: {
        friendly_name: "Cube Share unprotected usage",
        used: "10.5 TB",
        total: "10.0 TB",
        free: "0 TB",
      },
      last_changed: "",
      last_updated: "",
    };
    card.hass = withMockRegistry(hass);
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("unprotected");
    expect(card.shadowRoot?.innerHTML).toContain("Unprotected");
    // Verify width is clamped to 100%
    expect(card.shadowRoot?.innerHTML).toContain("width: 100%");
    document.body.removeChild(card);
  });

  it("ignores network card child-device entities in UnraidNetworkCard", async () => {
    const card = new UnraidNetworkCard();
    card.setConfig({ type: "custom:unraid-management-agent-network-card" });
    const hass = createMockHass();
    hass.devices!["nic_1"] = {
      id: "nic_1",
      name: "Network card (41:00)",
      identifiers: [["unraid_management_agent", "entry_nic_0000:41:00"]],
    };
    // A NIC device without a model is named "Network card (bb:dd)", so its
    // port entities contain "_network_" like the interface entities do
    const nicEntities = [
      "sensor.cube_network_card_41_00_eth0_link_speed",
      "sensor.cube_network_card_41_00_eth0_rx_power",
      "binary_sensor.cube_network_card_41_00_eth0_optic",
    ];
    for (const entityId of nicEntities) {
      hass.states[entityId] = {
        entity_id: entityId,
        state: "10000",
        attributes: {},
        last_changed: "",
        last_updated: "",
      };
      hass.entities![entityId] = {
        entity_id: entityId,
        device_id: "nic_1",
        platform: "unraid_management_agent",
      };
    }
    hass.entities!["sensor.cube_network_eth0_speed"] = {
      entity_id: "sensor.cube_network_eth0_speed",
      device_id: "dev_1",
      platform: "unraid_management_agent",
    };
    card.hass = withMockRegistry(hass);
    document.body.appendChild(card);
    await card.updateComplete;

    const names = (
      card as unknown as { getNetworkInterfaces(): Array<{ name: string }> }
    )
      .getNetworkInterfaces()
      .map((iface) => iface.name);
    expect(names).toEqual(["eth0"]);
    expect(card.shadowRoot?.innerHTML).not.toContain("CARD_41_00");
    document.body.removeChild(card);
  });

  it("filters placeholder IP states from connected count and formats small data rates", async () => {
    const card = new UnraidNetworkCard();
    card.setConfig({ type: "custom:unraid-management-agent-network-card" });
    const hass = createMockHass();
    // Add an unavailable interface
    hass.states["sensor.cube_network_eth1_ip_address"] = {
      entity_id: "sensor.cube_network_eth1_ip_address",
      state: "unavailable",
      attributes: { friendly_name: "Cube Network eth1 IP" },
      last_changed: "",
      last_updated: "",
    };
    hass.states["binary_sensor.cube_network_eth1_link"] = {
      entity_id: "binary_sensor.cube_network_eth1_link",
      state: "off",
      attributes: {},
      last_changed: "",
      last_updated: "",
    };
    hass.states["sensor.cube_network_eth1_rx_throughput"] = {
      entity_id: "sensor.cube_network_eth1_rx_throughput",
      state: "0.05", // 0.05 MB/s = 50.0 kB/s
      attributes: {},
      last_changed: "",
      last_updated: "",
    };
    card.hass = withMockRegistry(hass);
    document.body.appendChild(card);
    await card.updateComplete;

    // eth0 is connected, eth1 is unavailable/off -> still 1 connected
    expect(card.shadowRoot?.innerHTML).toContain("1 Connected");
    expect(card.shadowRoot?.innerHTML).toContain("50.0 kB/s");
    expect(card.shadowRoot?.innerHTML).not.toContain("unavailable");

    // When throughput reports 'unknown' or 'unavailable', placeholder '--' is shown
    card.hass = {
      ...hass,
      states: {
        ...hass.states,
        "sensor.cube_network_eth1_rx_throughput": {
          ...hass.states["sensor.cube_network_eth1_rx_throughput"]!,
          state: "unavailable",
        },
      },
    };
    await card.updateComplete;
    expect(card.shadowRoot?.innerHTML).toContain("--");
    expect(card.shadowRoot?.innerHTML).not.toContain("unavailable");
    document.body.removeChild(card);
  });

  it("renders UnraidNetworkCardEditor", async () => {
    const editor = new UnraidNetworkCardEditor();
    editor.setConfig({ type: "custom:unraid-management-agent-network-card", title: "My Network" });
    editor.hass = createMockHass();
    document.body.appendChild(editor);
    await editor.updateComplete;

    const form = editor.shadowRoot?.querySelector("ha-form") as any;
    expect(form.computeLabel({ name: "server" })).toBe("Unraid Management Agent server");
    expect(form.schema.find((field: any) => field.name === "title").selector).toEqual({ text: {} });
    document.body.removeChild(editor);
  });

  it("renders UnraidZfsCard with pools and ARC hit ratio", async () => {
    const card = new UnraidZfsCard();
    card.setConfig({ type: "custom:unraid-management-agent-zfs-card" });
    card.hass = createMockHass();
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("95%");
    expect(card.shadowRoot?.innerHTML).toContain("ARC Hit Ratio");
    expect(card.shadowRoot?.innerHTML).toContain("tank");
    expect(card.shadowRoot?.innerHTML).toContain("4.2 TB / 10 TB");
    expect(card.shadowRoot?.innerHTML).toContain("42%");
    document.body.removeChild(card);
  });

  it("renders UnraidZfsCard pools shown as separate devices", async () => {
    const card = new UnraidZfsCard();
    card.setConfig({ type: "custom:unraid-management-agent-zfs-card" });
    const hass = createMockHass();
    hass.devices = {
      ...hass.devices,
      pool_flash: {
        id: "pool_flash",
        name: "ZFS pool · flash",
        identifiers: [["unraid_management_agent", "uuid-1234_zfs_pool_flash"]],
        parent_device_id: "dev_1",
      },
      other_server_pool: {
        id: "other_server_pool",
        name: "ZFS pool · elsewhere",
        identifiers: [["unraid_management_agent", "other_zfs_pool_elsewhere"]],
        parent_device_id: "dev_2",
      },
    };
    const add = (
      entityId: string,
      deviceId: string,
      translationKey: string,
      state: string,
      attributes: Record<string, unknown> = {}
    ) => {
      hass.states[entityId] = {
        entity_id: entityId,
        state,
        attributes,
        last_changed: "",
        last_updated: "",
      };
      hass.entities![entityId] = {
        entity_id: entityId,
        device_id: deviceId,
        platform: "unraid_management_agent",
        translation_key: translationKey,
      };
    };
    // New install: entity IDs follow the device name, not the pool name.
    add("sensor.cube_zfs_pool_flash_usage", "pool_flash", "zfs_pool_device_usage", "35", {
      pool_name: "flash",
      total_size: "1.9 TB",
      used_size: "660 GB",
    });
    add("sensor.cube_zfs_pool_flash_health", "pool_flash", "zfs_pool_device_health", "DEGRADED", {
      pool_name: "flash",
    });
    add(
      "sensor.cube_zfs_pool_flash_corrupted_files",
      "pool_flash",
      "zfs_pool_device_corrupted_files",
      "2"
    );
    add("sensor.elsewhere_usage", "other_server_pool", "zfs_pool_device_usage", "99", {
      pool_name: "elsewhere",
    });
    card.hass = withMockRegistry(hass);
    document.body.appendChild(card);
    await card.updateComplete;

    const html = card.shadowRoot?.innerHTML ?? "";
    expect(html).toContain("flash");
    expect(html).toContain("660 GB / 1.9 TB");
    expect(html).toContain("DEGRADED");
    expect(html).not.toContain("elsewhere");
    expect(html).not.toContain("pool_flash");
    document.body.removeChild(card);
  });

  it("keeps corrupted-file counts per pool on the server device", async () => {
    const card = new UnraidZfsCard();
    card.setConfig({ type: "custom:unraid-management-agent-zfs-card" });
    const hass = createMockHass();
    const add = (entityId: string, translationKey: string | undefined, state: string, attributes: Record<string, unknown> = {}) => {
      hass.states[entityId] = { entity_id: entityId, state, attributes, last_changed: "", last_updated: "" };
      hass.entities![entityId] = {
        entity_id: entityId,
        device_id: "dev_1",
        platform: "unraid_management_agent",
        translation_key: translationKey,
      };
    };
    add("sensor.cube_zfs_tank_usage", "zfs_pool_usage", "42", { pool_name: "tank" });
    add("sensor.cube_zfs_flash_usage", "zfs_pool_usage", "10", { pool_name: "flash" });
    add("sensor.cube_zfs_tank_corrupted_files", undefined, "3");
    add("sensor.cube_zfs_flash_corrupted_files", undefined, "0");
    card.hass = withMockRegistry(hass);
    const pools = (
      card as unknown as { getPools(): { name: string; corruptedFiles?: number }[] }
    ).getPools();
    expect(pools.find((p) => p.name === "tank")?.corruptedFiles).toBe(3);
    expect(pools.find((p) => p.name === "flash")?.corruptedFiles).toBe(0);
  });

  it("matches pools by pool_name after pool devices are turned off", async () => {
    const card = new UnraidZfsCard();
    card.setConfig({ type: "custom:unraid-management-agent-zfs-card" });
    const hass = createMockHass();
    const add = (entityId: string, translationKey: string | undefined, state: string, attributes: Record<string, unknown>) => {
      hass.states[entityId] = { entity_id: entityId, state, attributes, last_changed: "", last_updated: "" };
      hass.entities![entityId] = {
        entity_id: entityId,
        device_id: "dev_1",
        platform: "unraid_management_agent",
        translation_key: translationKey,
      };
    };
    // Created on a pool device, now back on the server: IDs say "pool_flash".
    add("sensor.cube_zfs_pool_flash_usage", "zfs_pool_usage", "35", { pool_name: "flash" });
    add("sensor.cube_zfs_pool_flash_health", "zfs_pool_health", "DEGRADED", { pool_name: "flash" });
    add("sensor.cube_zfs_pool_flash_corrupted_files", undefined, "4", { pool_name: "flash" });
    card.hass = withMockRegistry(hass);
    const pools = (
      card as unknown as {
        getPools(): { name: string; health: string; corruptedFiles?: number }[];
      }
    ).getPools();
    const flash = pools.filter((p) => p.name === "flash");
    expect(flash).toHaveLength(1);
    expect(flash[0]?.health).toBe("DEGRADED");
    expect(flash[0]?.corruptedFiles).toBe(4);
    expect(pools.map((p) => p.name)).not.toContain("pool_flash");
  });

  it("does not pick a child device as the server", async () => {
    const card = new UnraidZfsCard();
    card.setConfig({ type: "custom:unraid-management-agent-zfs-card" });
    const hass = createMockHass();
    hass.devices = {
      pool_flash: {
        id: "pool_flash",
        name: "ZFS pool · flash",
        identifiers: [["unraid_management_agent", "uuid-1234_zfs_pool_flash"]],
        parent_device_id: "dev_1",
      },
      ...hass.devices,
    };
    card.hass = withMockRegistry(hass);
    const active = (
      card as unknown as { getActiveDevice(): { id: string } | undefined }
    ).getActiveDevice();
    expect(active?.id).toBe("dev_1");
  });

  it("renders ordinary fan1 and fan2 readings without a registry request", async () => {
    const hass = emptyFansHass();
    hass.callWS = vi.fn().mockResolvedValue([]);
    for (const [index, rpm] of [[1, 800], [2, 850]]) {
      const entity_id = `sensor.cube_nct6793_fan${index}`;
      hass.states[entity_id] = {
        entity_id, state: String(rpm), last_changed: "", last_updated: "",
        attributes: { unit_of_measurement: "RPM", friendly_name: `Fan ${index}` },
      };
      hass.entities![entity_id] = {
        entity_id, device_id: "dev_1", platform: "unraid_management_agent",
        translation_key: "fan",
      };
    }
    const card = await mountFansCard(hass);
    expect(card.shadowRoot?.textContent).toContain("800 RPM");
    expect(card.shadowRoot?.textContent).toContain("850 RPM");
    expect(hass.callWS).not.toHaveBeenCalled();
    card.remove();
  });

  it.each(["user", "integration"])("explains %s-disabled registry-only fan sensors", async (disabled_by) => {
    const hass = emptyFansHass();
    hass.callWS = vi.fn().mockResolvedValue([
      registeredFan({ disabled_by }),
      registeredFan({ entity_id: "sensor.cooling2", unique_id: "entry_fan_nct6793_fan2", disabled_by }),
    ]);
    const card = await mountFansCard(hass);
    expect(card.shadowRoot?.textContent).toContain("Fan sensors are disabled");
    expect(card.shadowRoot?.textContent).toContain("2 fan sensors are disabled");
    expect(card.shadowRoot?.textContent).toContain("Settings → Entities");
    expect(card.shadowRoot?.querySelector(".badge-online")).toBeNull();
    expect(hass.callWS).toHaveBeenCalledExactlyOnceWith({ type: "config/entity_registry/list" });
    card.remove();
  });

  it.each(["fan", "hwmon_device_fan", undefined])("recognizes stateless fans with translation key %s or legacy IDs", async (translation_key) => {
    const hass = emptyFansHass();
    hass.callWS = vi.fn().mockResolvedValue([registeredFan({
      disabled_by: null,
      translation_key,
      unique_id: translation_key ? "legacy_hardware_id" : "entry_fan_nct6793_fan1",
    })]);
    const card = await mountFansCard(hass);
    expect(card.shadowRoot?.textContent).toContain("Fan sensors are registered but have no state");
    expect(card.shadowRoot?.textContent).toContain("integration options and diagnostics");
    expect(card.shadowRoot?.textContent).not.toContain("Fan sensors are disabled");
    card.remove();
  });

  it.each(["absent", "rejected", "empty"])("uses generic guidance when the registry is %s", async (status) => {
    const hass = emptyFansHass();
    if (status === "rejected") hass.callWS = vi.fn().mockRejectedValue(new Error("Forbidden"));
    if (status === "empty") hass.callWS = vi.fn().mockResolvedValue([]);
    const card = await mountFansCard(hass);
    expect(card.shadowRoot?.textContent).toContain("No Fan Sensors Found");
    expect(card.shadowRoot?.textContent).toContain("integration diagnostics");
    expect(card.shadowRoot?.textContent).not.toContain("No cooling fans reported");
    expect(card.shadowRoot?.querySelector(".badge-online")).toBeNull();
    card.remove();
  });

  it("scopes registry evidence to Agent devices under the selected server", async () => {
    const hass = emptyFansHass();
    hass.devices!.other = { id: "other", name: "Other", identifiers: [["unraid_management_agent", "other"]] };
    hass.devices!.octo = {
      id: "octo", name: "Octo", identifiers: [["unraid_management_agent", "octo"]],
      via_device_id: "dev_1",
    };
    hass.callWS = vi.fn().mockResolvedValue([
      registeredFan({ device_id: "other" }),
      registeredFan({ platform: "unraid" }),
      registeredFan({ device_id: null }),
      registeredFan({ entity_id: "number.cube_fan_control" }),
      registeredFan({ entity_id: "sensor.cpu", translation_key: "cpu", unique_id: "entry_cpu" }),
      registeredFan({ entity_id: "sensor.gpu_fan_speed", translation_key: "gpu_fan_speed", unique_id: "entry_gpu_card_fan_speed" }),
      registeredFan({ device_id: "octo", disabled_by: null }),
    ]);
    const card = await mountFansCard(hass);
    expect(card.shadowRoot?.textContent).toContain("Fan sensors are registered but have no state");
    expect(card.shadowRoot?.textContent).not.toContain("Fan sensors are disabled");
    card.setConfig({ type: "custom:unraid-management-agent-fans-card", server: "missing" });
    await card.updateComplete;
    await card.updateComplete;
    expect(card.shadowRoot?.textContent).toContain("No Fan Sensors Found");
    card.remove();
  });

  it("caches registry results across state updates and refreshes on registry changes", async () => {
    const hass = emptyFansHass();
    const callWS = vi.fn().mockResolvedValue([registeredFan()]);
    hass.callWS = callWS;
    const card = await mountFansCard(hass);
    card.hass = { ...hass, states: { ...hass.states } };
    await card.updateComplete;
    expect(callWS).toHaveBeenCalledTimes(1);
    callWS.mockResolvedValue([registeredFan({ disabled_by: null })]);
    card.hass = { ...hass, entities: { ...hass.entities } };
    await card.updateComplete;
    await card.updateComplete;
    expect(callWS).toHaveBeenCalledTimes(2);
    expect(card.shadowRoot?.textContent).toContain("Fan sensors are registered but have no state");
    card.remove();
  });

  it.each([false, true])(
    "caches embedded dashboard registry requests across state updates (pending: %s)",
    async (pending) => {
      const hass = emptyFansHass();
      let resolveRegistry!: (entries: FullEntityRegistryEntry[]) => void;
      const registryResult = new Promise<FullEntityRegistryEntry[]>(
        (resolve) => {
          resolveRegistry = resolve;
        },
      );
      const callWS = vi.fn().mockReturnValue(registryResult);
      hass.callWS = callWS;
      if (!pending) resolveRegistry([registeredFan()]);
      const dashboard = new UnraidDashboardCard();
      dashboard.setConfig({
        type: "custom:unraid-management-agent-dashboard-card",
        server: "dev_1",
      });
      dashboard.hass = hass;
      document.body.appendChild(dashboard);
      await dashboard.updateComplete;
      dashboard
        .shadowRoot!.querySelector<HTMLButtonElement>("#tab-fans")!
        .click();
      await dashboard.updateComplete;
      const fans = dashboard.shadowRoot!.querySelector<UnraidFansCard>(
        "unraid-management-agent-fans-card",
      )!;
      await fans.updateComplete;
      await fans.updateComplete;

      for (let update = 0; update < 3; update += 1) {
        dashboard.hass = {
          ...hass,
          states: {
            ...hass.states,
            "sensor.unrelated": {
              entity_id: "sensor.unrelated",
              state: String(update),
              attributes: {},
              last_changed: "",
              last_updated: "",
            },
          },
        };
        await dashboard.updateComplete;
        await fans.updateComplete;
        await fans.updateComplete;
      }
      if (pending) resolveRegistry([registeredFan()]);
      await registryResult;
      await fans.updateComplete;
      await fans.updateComplete;
      expect(callWS).toHaveBeenCalledExactlyOnceWith({
        type: "config/entity_registry/list",
      });
      expect(fans.shadowRoot?.textContent).toContain(
        "Fan sensors are disabled",
      );
      dashboard.remove();
    },
  );

  it.each([false, true])(
    "filters cached registry entries for the current server (pending: %s)",
    async (pending) => {
      const hass = emptyFansHass();
      hass.devices!.other = {
        id: "other",
        name: "Other",
        identifiers: [["unraid_management_agent", "other"]],
      };
      let resolveRegistry!: (entries: FullEntityRegistryEntry[]) => void;
      const registryResult = new Promise<FullEntityRegistryEntry[]>(
        (resolve) => {
          resolveRegistry = resolve;
        },
      );
      const entries = [
        registeredFan(),
        registeredFan({
          entity_id: "sensor.other_cooling",
          device_id: "other",
          disabled_by: null,
        }),
      ];
      hass.callWS = vi.fn().mockReturnValue(registryResult);
      if (!pending) resolveRegistry(entries);
      const card = await mountFansCard(hass);
      if (!pending)
        expect(card.shadowRoot?.textContent).toContain(
          "Fan sensors are disabled",
        );

      card.setConfig({
        type: "custom:unraid-management-agent-fans-card",
        server: "other",
      });
      await card.updateComplete;
      if (pending) resolveRegistry(entries);
      await registryResult;
      await card.updateComplete;
      await card.updateComplete;
      expect(card.shadowRoot?.textContent).toContain(
        "Fan sensors are registered but have no state",
      );
      expect(card.shadowRoot?.textContent).not.toContain(
        "Fan sensors are disabled",
      );

      card.setConfig({
        type: "custom:unraid-management-agent-fans-card",
        server: "dev_1",
      });
      await card.updateComplete;
      expect(card.shadowRoot?.textContent).toContain(
        "Fan sensors are disabled",
      );
      expect(hass.callWS).toHaveBeenCalledExactlyOnceWith({
        type: "config/entity_registry/list",
      });
      card.remove();
    },
  );

  it.each(["entities", "devices", "callWS", "disconnect"])("ignores registry responses after %s changes", async (change) => {
    const hass = emptyFansHass();
    let resolveOld!: (entries: FullEntityRegistryEntry[]) => void;
    const oldResult = new Promise<FullEntityRegistryEntry[]>((resolve) => { resolveOld = resolve; });
    const callWS = vi.fn().mockReturnValueOnce(oldResult).mockResolvedValue([]);
    hass.callWS = callWS;
    const card = await mountFansCard(hass);
    if (change === "entities") card.hass = { ...hass, entities: { ...hass.entities } };
    if (change === "devices") card.hass = { ...hass, devices: { ...hass.devices } };
    if (change === "callWS") card.hass = { ...hass, callWS: (message) => callWS(message) };
    if (change === "disconnect") card.remove();
    resolveOld([registeredFan()]);
    await oldResult;
    await card.updateComplete;
    await card.updateComplete;
    expect(card.shadowRoot?.textContent).not.toContain("Fan sensors are disabled");
    if (change === "disconnect") {
      document.body.appendChild(card);
      await card.updateComplete;
      await card.updateComplete;
    }
    expect(callWS).toHaveBeenCalledTimes(2);
    card.remove();
  });

  it("renders UnraidFansCard with cooling fan telemetry", async () => {
    const card = new UnraidFansCard();
    card.setConfig({ type: "custom:unraid-management-agent-fans-card" });
    card.hass = createMockHass();
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("Fan 1");
    expect(card.shadowRoot?.innerHTML).toContain("1200 RPM");
    expect(card.shadowRoot?.innerHTML).toContain("1 Fan");
    document.body.removeChild(card);
  });

  it("renders UnraidFansCard fans of a USB controller device", async () => {
    const card = new UnraidFansCard();
    card.setConfig({ type: "custom:unraid-management-agent-fans-card" });
    const hass = createMockHass();
    hass.devices = {
      ...hass.devices,
      octo: {
        id: "octo",
        name: "Octo (fan controller)",
        identifiers: [["unraid_management_agent", "uuid-1234_hwmon_octo_x"]],
        parent_device_id: "dev_1",
      },
      other_octo: {
        id: "other_octo",
        name: "Octo (fan controller)",
        identifiers: [["unraid_management_agent", "other_hwmon_octo_y"]],
        parent_device_id: "dev_2",
      },
    };
    const add = (entityId: string, deviceId: string, name: string, rpm: string) => {
      hass.states[entityId] = {
        entity_id: entityId,
        state: rpm,
        attributes: { friendly_name: name, unit_of_measurement: "RPM" },
        last_changed: "",
        last_updated: "",
      };
      hass.entities![entityId] = {
        entity_id: entityId,
        device_id: deviceId,
        platform: "unraid_management_agent",
      };
    };
    add("sensor.cube_fan_octo_fan8", "octo", "Octo (fan controller) Coolant Flow (rpm)", "742");
    add("sensor.other_fan_octo_fan1", "other_octo", "Other server fan", "999");
    card.hass = withMockRegistry(hass);
    document.body.appendChild(card);
    await card.updateComplete;

    const html = card.shadowRoot?.innerHTML ?? "";
    expect(html).toContain("742 RPM");
    expect(html).toContain("1200 RPM");
    expect(html).not.toContain("999 RPM");
    document.body.removeChild(card);
  });

  it("lists number-only fan controls of a USB controller device, not of another server", async () => {
    const card = new UnraidFansCard();
    card.setConfig({ type: "custom:unraid-management-agent-fans-card" });
    const hass = createMockHass();
    for (const id of Object.keys(hass.states)) {
      if (id.startsWith("sensor.") && id.includes("fan")) delete hass.states[id];
    }
    hass.devices = {
      ...hass.devices,
      octo: {
        id: "octo",
        name: "Octo (fan controller)",
        identifiers: [["unraid_management_agent", "uuid-1234_hwmon_octo_x"]],
        parent_device_id: "dev_1",
      },
      other_octo: {
        id: "other_octo",
        name: "Octo (fan controller)",
        identifiers: [["unraid_management_agent", "other_hwmon_octo_y"]],
        parent_device_id: "dev_2",
      },
    };
    const add = (entityId: string, deviceId: string, name: string, rpm: number) => {
      hass.states[entityId] = {
        entity_id: entityId,
        state: "50",
        attributes: { friendly_name: name, rpm, fan_id: entityId },
        last_changed: "",
        last_updated: "",
      };
      hass.entities![entityId] = {
        entity_id: entityId,
        device_id: deviceId,
        platform: "unraid_management_agent",
      };
    };
    add("number.cube_fan_octo_fan2", "octo", "Octo child fan", 1234);
    add("number.other_fan_octo_fan1", "other_octo", "Unrelated fan", 4321);
    card.hass = withMockRegistry(hass);
    document.body.appendChild(card);
    await card.updateComplete;

    const html = card.shadowRoot?.innerHTML ?? "";
    expect(html).toContain("1234 RPM");
    expect(html).not.toContain("4321 RPM");
    document.body.removeChild(card);
  });

  it("renders UnraidGpuCard with GPU loads and temperatures", async () => {
    const card = new UnraidGpuCard();
    card.setConfig({ type: "custom:unraid-management-agent-gpu-card" });
    card.hass = createMockHass();
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("NVIDIA RTX 3080");
    expect(card.shadowRoot?.innerHTML).toContain("45%");
    expect(card.shadowRoot?.innerHTML).toContain("55°C");
    document.body.removeChild(card);
  });

  it("renders UnraidGpuCard with named GPU slug entities like Intel UHD Graphics", async () => {
    const card = new UnraidGpuCard();
    card.setConfig({ type: "custom:unraid-management-agent-gpu-card" });
    const hass = createMockHass();
    // Add named GPU slug entities
    hass.states["sensor.cube_gpu_intel_uhd_graphics_630_utilization"] = {
      entity_id: "sensor.cube_gpu_intel_uhd_graphics_630_utilization",
      state: "15.0",
      attributes: {
        friendly_name: "Cube GPU Intel UHD Graphics 630 Utilization",
        gpu_name: "Intel UHD Graphics 630",
        gpu_driver_version: "6.18.38-Unraid",
      },
      last_changed: "",
      last_updated: "",
    };
    hass.states["sensor.cube_gpu_intel_uhd_graphics_630_temperature"] = {
      entity_id: "sensor.cube_gpu_intel_uhd_graphics_630_temperature",
      state: "42.0",
      attributes: {
        friendly_name: "Cube GPU Intel UHD Graphics 630 Temperature",
      },
      last_changed: "",
      last_updated: "",
    };
    hass.states["sensor.cube_gpu_intel_uhd_graphics_630_power"] = {
      entity_id: "sensor.cube_gpu_intel_uhd_graphics_630_power",
      state: "8.5",
      attributes: {
        friendly_name: "Cube GPU Intel UHD Graphics 630 Power",
      },
      last_changed: "",
      last_updated: "",
    };
    hass.states["sensor.cube_gpu_intel_uhd_graphics_630_energy"] = {
      entity_id: "sensor.cube_gpu_intel_uhd_graphics_630_energy",
      state: "1.25",
      attributes: {
        friendly_name: "Cube GPU Intel UHD Graphics 630 Energy",
      },
      last_changed: "",
      last_updated: "",
    };
    card.hass = withMockRegistry(hass);
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("Intel UHD Graphics 630");
    expect(card.shadowRoot?.innerHTML).toContain("15%");
    expect(card.shadowRoot?.innerHTML).toContain("42°C");
    expect(card.shadowRoot?.innerHTML).toContain("9W");
    expect(card.shadowRoot?.innerHTML).toContain("1.25 kWh");
    expect(card.shadowRoot?.innerHTML).toContain("6.18.38-Unraid");
    document.body.removeChild(card);
  });

  it("renders UnraidGpuCard with GPU sensors on GPU devices (GPUs as separate devices)", async () => {
    const card = new UnraidGpuCard();
    card.setConfig({ type: "custom:unraid-management-agent-gpu-card" });
    const hass = createMockHass();
    // Each GPU's sensors live on a "GPU · <name>" child device of the server.
    // A 4090 took index 0 from the 3070: the index-0 sensors kept their 3070
    // entity IDs and moved to the 4090's device, and the 3070's new index-1
    // sensors got "_2" suffixed entity IDs.
    hass.devices!["gpu_4090"] = {
      id: "gpu_4090",
      name: "GPU · NVIDIA GeForce RTX 4090",
      identifiers: [["unraid_management_agent", "uuid-1234_gpu_uuid_gpu-4090"]],
      parent_device_id: "dev_1",
    };
    hass.devices!["gpu_3070"] = {
      id: "gpu_3070",
      name: "GPU · NVIDIA GeForce RTX 3070",
      identifiers: [["unraid_management_agent", "uuid-1234_gpu_uuid_gpu-3070"]],
      parent_device_id: "dev_1",
    };
    hass.devices!["gpu_igpu"] = {
      id: "gpu_igpu",
      name: "GPU · Intel UHD Graphics 770",
      name_by_user: "Transcoder",
      identifiers: [["unraid_management_agent", "uuid-1234_gpu_pci_0000:00:02.0"]],
      parent_device_id: "dev_1",
    };
    // A GPU of another server must not show up
    hass.devices!["other_server"] = {
      id: "other_server",
      name: "Other",
      identifiers: [["unraid_management_agent", "uuid-9999"]],
    };
    hass.devices!["other_gpu"] = {
      id: "other_gpu",
      name: "GPU · NVIDIA GeForce RTX 5090",
      identifiers: [["unraid_management_agent", "uuid-9999_gpu_index_0"]],
      parent_device_id: "other_server",
    };
    const rtx3070 = "sensor.cube_gpu_nvidia_geforce_rtx_3070";
    const sensors: Array<[string, string, string, string, Record<string, unknown>]> = [
      [`${rtx3070}_utilization`, "gpu_4090", "88", "gpu_device_utilization", { gpu_name: "NVIDIA GeForce RTX 4090", gpu_driver_version: "615.78.08" }],
      [`${rtx3070}_temperature`, "gpu_4090", "71.0", "gpu_device_temperature", {}],
      [`${rtx3070}_vram_usage`, "gpu_4090", "50.0", "gpu_device_vram_usage", {}],
      [`${rtx3070}_vram_total`, "gpu_4090", "24.0", "gpu_device_vram_total", {}],
      [`${rtx3070}_utilization_2`, "gpu_3070", "12", "gpu_device_utilization", { gpu_name: "NVIDIA GeForce RTX 3070" }],
      [`${rtx3070}_temperature_2`, "gpu_3070", "61.0", "gpu_device_temperature", {}],
      ["sensor.cube_gpu_intel_uhd_graphics_770_temperature", "gpu_igpu", "38.0", "gpu_device_temperature", {}],
      ["sensor.cube_gpu_intel_uhd_graphics_770_utilization", "gpu_igpu", "7", "gpu_device_utilization", { gpu_name: "Intel UHD Graphics 770" }],
      ["sensor.other_gpu_nvidia_geforce_rtx_5090_utilization", "other_gpu", "99", "gpu_device_utilization", {}],
    ];
    for (const [entityId, deviceId, state, translationKey, attributes] of sensors) {
      hass.states[entityId] = {
        entity_id: entityId,
        state,
        attributes,
        last_changed: "",
        last_updated: "",
      };
      hass.entities![entityId] = {
        entity_id: entityId,
        device_id: deviceId,
        platform: "unraid_management_agent",
        translation_key: translationKey,
      };
    }
    // The server's own GPU sensors are still found by entity ID
    hass.entities!["sensor.cube_gpu_0_utilization"] = {
      entity_id: "sensor.cube_gpu_0_utilization",
      device_id: "dev_1",
      platform: "unraid_management_agent",
    };
    card.hass = withMockRegistry(hass);
    document.body.appendChild(card);
    await card.updateComplete;

    const html = card.shadowRoot?.innerHTML ?? "";
    const text = card.shadowRoot?.textContent?.replace(/\s+/g, " ") ?? "";
    expect(text).toContain("NVIDIA GeForce RTX 4090");
    expect(text).toContain("NVIDIA GeForce RTX 3070");
    expect(html).not.toContain("· NVIDIA");
    expect(html).toContain("71°C");
    expect(html).toContain("61°C");
    expect(html).toContain("615.78.08");
    // The name the user gave the GPU device wins over the GPU model
    expect(text).toContain("Transcoder");
    expect(text).not.toContain("Intel UHD Graphics 770");
    expect(html).toContain("38°C");
    expect(text).not.toContain("RTX 5090");
    expect(text).toContain("NVIDIA RTX 3080");
    expect(text).toContain("4 GPUs");
    document.body.removeChild(card);
  });

  it("renders UnraidGpuCard with GPU sensors on the server device (option off)", async () => {
    const card = new UnraidGpuCard();
    card.setConfig({ type: "custom:unraid-management-agent-gpu-card" });
    const hass = createMockHass();
    const sensors: Array<[string, string, string, Record<string, unknown>]> = [
      ["sensor.cube_gpu_nvidia_geforce_rtx_3070_utilization", "12", "gpu_utilization", { gpu_name: "NVIDIA GeForce RTX 3070", gpu_driver_version: "615.78.08" }],
      ["sensor.cube_gpu_nvidia_geforce_rtx_3070_temperature", "61.0", "gpu_temperature", {}],
      ["sensor.cube_gpu_nvidia_geforce_rtx_3070_vram_usage", "3.0", "gpu_vram_usage", {}],
    ];
    for (const [entityId, state, translationKey, attributes] of sensors) {
      const metric = translationKey.replace("gpu_", "").replace("vram_usage", "VRAM Usage");
      hass.states[entityId] = {
        entity_id: entityId,
        state,
        attributes: {
          friendly_name: `CUBE GPU NVIDIA GeForce RTX 3070 ${metric.charAt(0).toUpperCase()}${metric.slice(1)}`,
          ...attributes,
        },
        last_changed: "",
        last_updated: "",
      };
      hass.entities![entityId] = {
        entity_id: entityId,
        device_id: "dev_1",
        platform: "unraid_management_agent",
        translation_key: translationKey,
      };
    }
    card.hass = withMockRegistry(hass);
    document.body.appendChild(card);
    await card.updateComplete;

    const html = card.shadowRoot?.innerHTML ?? "";
    const text = card.shadowRoot?.textContent?.replace(/\s+/g, " ") ?? "";
    expect(text).toContain("NVIDIA GeForce RTX 3070");
    expect(html).toContain("61°C");
    expect(html).toContain("615.78.08");
    expect(text).toContain("NVIDIA RTX 3080");
    expect(text).toContain("2 GPUs");
    document.body.removeChild(card);
  });

  it("renders UnraidGpuCard with suffixed sensors on the server device after an index shift", async () => {
    const card = new UnraidGpuCard();
    card.setConfig({ type: "custom:unraid-management-agent-gpu-card" });
    const hass = createMockHass();
    // A 4090 took index 0: the index-0 sensors kept their 3070 entity IDs, and
    // the 3070's index-1 sensors got "_2" suffixed entity IDs
    const rtx3070 = "sensor.cube_gpu_nvidia_geforce_rtx_3070";
    const sensors: Array<[string, string, string, Record<string, unknown>]> = [
      [`${rtx3070}_utilization`, "88", "CUBE GPU NVIDIA GeForce RTX 4090 Utilization", { gpu_name: "NVIDIA GeForce RTX 4090" }],
      [`${rtx3070}_temperature`, "71.0", "CUBE GPU NVIDIA GeForce RTX 4090 Temperature", {}],
      [`${rtx3070}_utilization_2`, "12", "CUBE GPU NVIDIA GeForce RTX 3070 Utilization", { gpu_name: "NVIDIA GeForce RTX 3070" }],
      [`${rtx3070}_temperature_2`, "61.0", "CUBE GPU NVIDIA GeForce RTX 3070 Temperature", {}],
    ];
    for (const [entityId, state, friendlyName, attributes] of sensors) {
      hass.states[entityId] = {
        entity_id: entityId,
        state,
        attributes: { friendly_name: friendlyName, ...attributes },
        last_changed: "",
        last_updated: "",
      };
      hass.entities![entityId] = {
        entity_id: entityId,
        device_id: "dev_1",
        platform: "unraid_management_agent",
      };
    }
    card.hass = withMockRegistry(hass);
    document.body.appendChild(card);
    await card.updateComplete;

    const html = card.shadowRoot?.innerHTML ?? "";
    const text = card.shadowRoot?.textContent?.replace(/\s+/g, " ") ?? "";
    expect(text).toContain("NVIDIA GeForce RTX 4090");
    expect(text).toContain("NVIDIA GeForce RTX 3070");
    expect(html).toContain("71°C");
    expect(html).toContain("61°C");
    expect(text).toContain("3 GPUs");
    document.body.removeChild(card);
  });

  it("never offers or picks a child device as the Unraid server", async () => {
    const card = new UnraidGpuCard();
    card.setConfig({ type: "custom:unraid-management-agent-gpu-card" });
    const hass = createMockHass();
    // Child devices can be listed before their server device
    hass.devices = {
      gpu_3070: {
        id: "gpu_3070",
        name: "GPU · NVIDIA GeForce RTX 3070",
        identifiers: [["unraid_management_agent", "uuid-1234_gpu_uuid_gpu-3070"]],
        parent_device_id: "dev_1",
      },
      ...hass.devices,
    };
    card.hass = withMockRegistry(hass);
    document.body.appendChild(card);
    await card.updateComplete;
    expect(card.shadowRoot?.innerHTML).toContain("CUBE");
    document.body.removeChild(card);

    const editor = new UnraidGpuCardEditor();
    editor.hass = hass;
    editor.setConfig({ type: "custom:unraid-management-agent-gpu-card" });
    document.body.appendChild(editor);
    await editor.updateComplete;
    const form = editor.shadowRoot?.querySelector("ha-form") as any;
    expect(form.schema[0].selector.select.options.map((option: any) => option.label)).toEqual([
      "Automatically select an Agent server", "CUBE",
    ]);
    document.body.removeChild(editor);
  });

  it("renders UnraidNotificationsCard with unread counts", async () => {
    const card = new UnraidNotificationsCard();
    card.setConfig({ type: "custom:unraid-management-agent-notifications-card" });
    card.hass = createMockHass();
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("Notifications Center");
    expect(card.shadowRoot?.innerHTML).toContain("Critical Issues");
    expect(card.shadowRoot?.innerHTML).toContain("Action Required");
    // Without the archive_all_notifications control entity, no mutating action buttons render
    expect(card.shadowRoot?.textContent).not.toContain("Archive All");
    expect(card.shadowRoot?.textContent).not.toContain("Purge Archive");
    document.body.removeChild(card);
  });

  it("UnraidNotificationsCard dispatches bulk archive, importance archive, and confirmed purge actions", async () => {
    const mockHass = createMockHass();
    mockHass.callService = vi.fn(async () => undefined);
    mockHass.states["sensor.cube_notifications"] = {
      entity_id: "sensor.cube_notifications",
      state: "3",
      attributes: { unread_count: 3, archived_count: 4, total_count: 7 },
      last_changed: "2026-01-01T00:00:00Z",
      last_updated: "2026-01-01T00:00:00Z",
    };
    mockHass.states["button.cube_archive_all_notifications"] = {
      entity_id: "button.cube_archive_all_notifications",
      state: "unknown",
      attributes: {},
      last_changed: "2026-01-01T00:00:00Z",
      last_updated: "2026-01-01T00:00:00Z",
    };
    mockHass.entities!["sensor.cube_notifications"] = {
      entity_id: "sensor.cube_notifications",
      device_id: "dev_1",
      platform: "unraid_management_agent",
      translation_key: "notifications",
    };
    mockHass.entities!["button.cube_archive_all_notifications"] = {
      entity_id: "button.cube_archive_all_notifications",
      device_id: "dev_1",
      platform: "unraid_management_agent",
      translation_key: "archive_all_notifications",
    };

    const card = new UnraidNotificationsCard();
    card.setConfig({ type: "custom:unraid-management-agent-notifications-card" });
    card.hass = mockHass;
    document.body.appendChild(card);
    try {
      await card.updateComplete;
      const buttons = () =>
        Array.from(card.shadowRoot!.querySelectorAll<HTMLButtonElement>("button"));
      const findBtn = (label: string) =>
        buttons().find((b) => b.textContent?.trim() === label);

      const archiveNotices = findBtn("Archive Notices");
      expect(archiveNotices).toBeDefined();
      archiveNotices!.click();
      await Promise.resolve();
      await card.updateComplete;
      expect(mockHass.callService).toHaveBeenCalledWith(
        "unraid_management_agent",
        "archive_notifications",
        { config_entry_id: "uuid-1234", importance: "info" }
      );

      const archiveAll = findBtn("Archive All");
      expect(archiveAll).toBeDefined();
      archiveAll!.click();
      await Promise.resolve();
      await card.updateComplete;
      expect(mockHass.callService).toHaveBeenCalledWith(
        "unraid_management_agent",
        "archive_notifications",
        { config_entry_id: "uuid-1234" }
      );

      const purgeBtn = findBtn("Purge Archive (4)");
      expect(purgeBtn).toBeDefined();
      purgeBtn!.click();
      await card.updateComplete;
      // Purge must require confirmation before calling the service
      expect(mockHass.callService).toHaveBeenCalledTimes(2);

      const confirmPurge = findBtn("Purge");
      expect(confirmPurge).toBeDefined();
      confirmPurge!.click();
      await Promise.resolve();
      await card.updateComplete;
      expect(mockHass.callService).toHaveBeenCalledWith(
        "unraid_management_agent",
        "purge_archived_notifications",
        { config_entry_id: "uuid-1234" }
      );
    } finally {
      card.remove();
    }
  });

  it("renders UnraidMaintenanceCard with flash and parity telemetry", async () => {
    const card = new UnraidMaintenanceCard();
    card.setConfig({ type: "custom:unraid-management-agent-maintenance-card" });
    card.hass = createMockHass();
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("Maintenance &amp; Operations");
    expect(card.shadowRoot?.innerHTML).toContain("Flash Boot Drive");
    expect(card.shadowRoot?.innerHTML).toContain("Parity Health");
    document.body.removeChild(card);
  });

  it("renders live plugin update progress and installability on UnraidMaintenanceCard", async () => {
    const card = new UnraidMaintenanceCard();
    card.setConfig({ type: "custom:unraid-management-agent-maintenance-card" });
    const hass = createMockHass();
    const now = "2026-01-01T00:00:00Z";
    hass.states["sensor.cube_plugins_with_updates"] = {
      entity_id: "sensor.cube_plugins_with_updates",
      state: "2",
      attributes: {},
      last_changed: now,
      last_updated: now,
    };
    const caPlugin = {
      entity_id: "update.cube_plugin_community_applications",
      state: "on",
      attributes: {
        title: "community.applications",
        installed_version: "2026.10.01",
        latest_version: "2026.11.01",
        supported_features: 5,
        in_progress: false,
      },
      last_changed: now,
      last_updated: now,
    };
    hass.states[caPlugin.entity_id] = caPlugin;
    hass.states["update.cube_plugin_unraid_management_agent"] = {
      entity_id: "update.cube_plugin_unraid_management_agent",
      state: "on",
      attributes: {
        title: "unraid-management-agent",
        installed_version: "2026.10.01",
        latest_version: "2026.12.01",
        supported_features: 0,
        protected: true,
        in_progress: false,
      },
      last_changed: now,
      last_updated: now,
    };
    const wrapped = withMockRegistry(hass);
    wrapped.entities = {
      ...wrapped.entities,
      "update.cube_plugin_community_applications": {
        entity_id: "update.cube_plugin_community_applications",
        device_id: "dev_1",
        platform: "unraid_management_agent",
        translation_key: "plugin",
      },
      "update.cube_plugin_unraid_management_agent": {
        entity_id: "update.cube_plugin_unraid_management_agent",
        device_id: "dev_1",
        platform: "unraid_management_agent",
        translation_key: "plugin",
      },
    };
    card.hass = wrapped;
    document.body.appendChild(card);
    await card.updateComplete;

    const htmlPending = card.shadowRoot?.innerHTML ?? "";
    expect(htmlPending).toContain("1 installable");
    expect(htmlPending).toContain("community.applications");
    expect(htmlPending).toContain("INSTALLABLE");
    expect(htmlPending).toContain("unraid-management-agent");
    expect(htmlPending).toContain("PROTECTED");

    // Live in-progress state
    card.hass = {
      ...wrapped,
      states: {
        ...wrapped.states,
        [caPlugin.entity_id]: {
          ...caPlugin,
          attributes: {
            ...caPlugin.attributes,
            in_progress: true,
          },
        },
      },
    };
    await card.updateComplete;

    const htmlUpdating = card.shadowRoot?.innerHTML ?? "";
    expect(htmlUpdating).toContain("Updating Plugins");
    expect(htmlUpdating).toContain("UPDATING");
    expect(htmlUpdating).toContain("Updating community.applications in progress");
    document.body.removeChild(card);
  });

  it("renders UnraidRemoteSharesCard with remote share usage and mount status", async () => {
    const card = new UnraidRemoteSharesCard();
    card.setConfig({ type: "custom:unraid-management-agent-remote-shares-card" });
    card.hass = createMockHass();
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("backup");
    expect(card.shadowRoot?.innerHTML).toContain("350 GB / 1 TB");
    expect(card.shadowRoot?.innerHTML).toContain("35%");
    document.body.removeChild(card);
  });

  it("renders UnraidUnassignedDevicesCard with external disks", async () => {
    const card = new UnraidUnassignedDevicesCard();
    card.setConfig({ type: "custom:unraid-management-agent-unassigned-devices-card" });
    card.hass = createMockHass();
    document.body.appendChild(card);
    await card.updateComplete;

    expect(card.shadowRoot?.innerHTML).toContain("dev1");
    expect(card.shadowRoot?.innerHTML).toContain("2 TB");
    expect(card.shadowRoot?.innerHTML).toContain("MOUNTED");
    document.body.removeChild(card);
  });
});


describe("dashboard label and preview safeguards", () => {
  const labelledCards = [
    UnraidSharesCard, UnraidStorageCard, UnraidVmCard, UnraidDockerCard,
    UnraidFansCard, UnraidGpuCard, UnraidUnassignedDevicesCard, UnraidRemoteSharesCard,
  ];

  for (const Card of labelledCards) {
    it(`${Card.name} uses the guarded HA display name`, async () => {
      const card = new Card();
      card.setConfig({ type: "test" });
      card.hass = { ...createMockHass(), callService: vi.fn(async () => undefined), formatEntityName: vi.fn(() => "FormattedLabel") };
      document.body.appendChild(card);
      try {
        await card.updateComplete;
        expect(card.hass.formatEntityName).toHaveBeenCalled();
        expect(card.shadowRoot?.textContent).toContain("FormattedLabel");
        expect(card.hass.callService).not.toHaveBeenCalled();
      } finally {
        card.remove();
      }
    });

    it(`${Card.name} keeps existing labels if the formatter fails`, async () => {
      const card = new Card();
      card.setConfig({ type: "test" });
      card.hass = createMockHass();
      document.body.appendChild(card);
      try {
        await card.updateComplete;
        const labels = card.shadowRoot?.textContent;
        for (const formatter of [
          () => { throw new Error("unsupported formatter"); },
          () => "", () => "   ", () => undefined, () => 42,
          "not a function" as unknown as HomeAssistant["formatEntityName"],
        ]) {
          card.hass = { ...createMockHass(), callService: vi.fn(async () => undefined), formatEntityName: formatter };
          await card.updateComplete;
          expect(card.shadowRoot?.textContent).toBe(labels);
          expect(card.hass.callService).not.toHaveBeenCalled();
        }
      } finally {
        card.remove();
      }
    });
  }

  it("all 15 cards render empty preview config without service calls", async () => {
    for (const { type } of window.customCards ?? []) {
      const card = document.createElement(type) as UnraidServerCard;
      card.setConfig({});
      document.body.appendChild(card);
      try {
        await card.updateComplete;
        expect(card.shadowRoot?.querySelector("ha-card")).not.toBeNull();
        card.hass = { ...createMockHass(), states: {}, entities: {}, callService: vi.fn(async () => undefined) };
        await card.updateComplete;
        expect(card.shadowRoot?.querySelector("ha-card")).not.toBeNull();
        expect(card.hass.callService).not.toHaveBeenCalled();
      } finally {
        card.remove();
      }
    }
  });
});

describe("Unraid Management Agent isolation", () => {
  it("registers 15 branded cards and editors without claiming generic Unraid tags", () => {
    expect(window.customCards).toHaveLength(15);
    for (const card of window.customCards ?? []) {
      expect(card.type).toMatch(/^unraid-management-agent-/);
      expect(card.name).toMatch(/^Unraid Management Agent /);
      expect(card.preview).toBe(true);
      expect(customElements.get(`${card.type}-editor`)).toBeDefined();
      expect(customElements.get(card.type.replace("unraid-management-agent-", "unraid-"))).toBeUndefined();
    }
  });

  it("ignores same-name Unraid servers, foreign entities on Agent devices, and unknown ownership", () => {
    const hass = createMockHass();
    hass.devices!.foreign = { id: "foreign", name: "CUBE", identifiers: [["unraid", "other"]] };
    const ids = ["switch.cube_container_foreign", "switch.cube_container_spoof", "switch.cube_container_unknown"];
    for (const entity_id of ids) {
      hass.states[entity_id] = { entity_id, state: "on", attributes: { friendly_name: "Foreign container" }, last_changed: "", last_updated: "" };
    }
    hass.entities![ids[0]!] = { entity_id: ids[0]!, platform: "unraid", device_id: "foreign", translation_key: "docker_container" };
    hass.entities![ids[1]!] = { entity_id: ids[1]!, platform: "unraid", device_id: "dev_1", translation_key: "docker_container" };
    const card = new UnraidDockerCard() as any;
    card.setConfig({ type: "custom:unraid-management-agent-docker-card" });
    card.hass = hass;
    expect(card.getUnraidDevices().map((d: any) => d.id)).toEqual(["dev_1"]);
    expect(card.getContainers().map((c: any) => c.name)).not.toContain("Foreign container");
    expect(card.findEntity(ids[0])).toBeUndefined();
    expect(card.findEntity(/container_foreign/)).toBeUndefined();
    expect(card.getEntity("container_foreign", "switch")).toBeUndefined();
    expect(card.getEntities("docker_container").map((s: any) => s.entity_id)).not.toEqual(expect.arrayContaining(ids));
  });

  it("fails closed for missing/partial registries and an explicitly missing server", () => {
    const card = new UnraidDockerCard() as any;
    const hass = createMockHass();
    card.setConfig({ type: "custom:unraid-management-agent-docker-card" });
    card.hass = { ...hass, entities: undefined };
    expect(card.getContainers()).toEqual([]);
    card.hass = { ...hass, entities: {} };
    expect(card.getContainers()).toEqual([]);
    card.hass = hass;
    card.setConfig({ type: "custom:unraid-management-agent-docker-card", server: "missing" });
    expect(card.getActiveDevice()).toBeUndefined();
    expect(card.getContainers()).toEqual([]);
    expect(UnraidDockerCard.getStubConfig(hass)).toEqual({ server: "dev_1" });
  });

  it("walks shuffled descendants recursively and leaves foreign or cyclic trees out", () => {
    const hass = createMockHass();
    const device = (id: string, parent: string, foreign = false) => ({ id, name: id, identifiers: [[foreign ? "unraid" : "unraid_management_agent", id]] as [string,string][], parent_device_id: parent });
    hass.devices = {
      deep: device("deep", "nested"), nested: device("nested", "docker"),
      docker: { ...device("docker", "dev_1"), via_device_id: "dev_1", parent_device_id: undefined },
      foreign: device("foreign", "dev_1", true),
      cycle_a: device("cycle_a", "cycle_b"), cycle_b: device("cycle_b", "cycle_a"),
      ...hass.devices,
    };
    const card = new UnraidDockerCard() as any;
    card.setConfig({ type: "custom:unraid-management-agent-docker-card" }); card.hass = hass;
    expect([...card.getServerDeviceIds("dev_1")].sort()).toEqual(["deep", "dev_1", "docker", "nested"]);
  });

  it("does not dispatch stale or foreign controls and uses explicit container actions", async () => {
    const hass = createMockHass(); hass.callService = vi.fn(async () => undefined);
    const card = new UnraidDockerCard() as any;
    card.setConfig({ type: "custom:unraid-management-agent-docker-card" }); card.hass = hass;
    await card.toggleEntity("switch.foreign_container"); await card.pressButton("button.foreign_restart");
    expect(hass.callService).not.toHaveBeenCalled();
    const own = Object.keys(hass.states).find((id) => id.startsWith("switch.") && id.includes("container"))!;
    await card.runContainerAction(own, "start");
    expect(hass.callService).toHaveBeenCalledExactlyOnceWith("switch", "turn_on", { entity_id: own });
    card.handleToggle(own, true, "Own container");
    expect(hass.callService).toHaveBeenCalledTimes(1);
    expect(card._pendingAction.action).toBe("stop");
  });

  it("offers only Agent roots in native editor controls and round-trips existing settings", async () => {
    const hass = createMockHass();
    hass.devices!.foreign = { id: "foreign", name: "Other Unraid", identifiers: [["unraid", "other"]] };
    const editor = new UnraidServerCardEditor(); editor.hass = hass;
    editor.setConfig({ type: "custom:unraid-management-agent-server-card", server: "CUBE", title: "Old", hide_header: true });
    document.body.append(editor); await editor.updateComplete;
    const form = editor.shadowRoot!.querySelector("ha-form") as any;
    expect(form.data.server).toBe("dev_1");
    expect(form.schema[0].selector.select.options.map((v: any) => v.value)).toEqual(["", "dev_1"]);
    const changed = vi.fn(); editor.addEventListener("config-changed", changed);
    form.dispatchEvent(new CustomEvent("value-changed", { detail: { value: { server: "dev_1", title: "" } }, bubbles: true, composed: true }));
    expect(changed.mock.calls[0]![0].detail.config).toEqual({ type: "custom:unraid-management-agent-server-card", server: "dev_1", hide_header: true });
    editor.remove();
  });

  it("does not add unsupported defaults when a native form emits all of its data", async () => {
    const editor = new UnraidSharesCardEditor(); editor.hass = createMockHass();
    editor.setConfig({ type: "custom:unraid-management-agent-shares-card" });
    document.body.append(editor); await editor.updateComplete;
    const form = editor.shadowRoot!.querySelector("ha-form") as any;
    expect(form.data).not.toHaveProperty("view_mode");
    expect(form.data).not.toHaveProperty("show_system_info");
    const changed = vi.fn(); editor.addEventListener("config-changed", changed);
    form.dispatchEvent(new CustomEvent("value-changed", { detail: { value: { ...form.data, title: "Shares" } }, bubbles: true, composed: true }));
    expect(changed.mock.calls[0]![0].detail.config).toEqual({ type: "custom:unraid-management-agent-shares-card", title: "Shares" });
    editor.remove();
  });


  it("keeps distinctive container names visible without renaming entities", () => {
    const hass = createMockHass();
    const entity = Object.values(hass.states).find((state) => state.entity_id.startsWith("switch.") && state.entity_id.includes("container"))!;
    entity.attributes.friendly_name = "CUBE Container ci-runner-1";
    const card = new UnraidDockerCard() as any;
    card.setConfig({ type: "custom:unraid-management-agent-docker-card" }); card.hass = hass;
    const container = card.getContainers().find((c: any) => c.switchEntityId === entity.entity_id);
    expect(container.name).toBe("ci-runner-1");
    expect(entity.attributes.friendly_name).toBe("CUBE Container ci-runner-1");
    entity.attributes.friendly_name = "CUBE custom name";
    expect(card.getContainers().find((c: any) => c.switchEntityId === entity.entity_id).name).toBe("CUBE custom name");
  });

});

describe("Live entity formatting", () => {
  const entity = (state: string, unit?: string) => ({
    entity_id: "sensor.x",
    state,
    attributes: unit ? { unit_of_measurement: unit } : {},
    last_changed: "",
    last_updated: "",
  });

  it("uses the unit a rate entity reports", () => {
    expect(formatDataRate(entity("316.84", "kbit/s"))).toBe("316.8 kbit/s");
    expect(formatDataRate(entity("2500", "kbit/s"))).toBe("2.50 Mbit/s");
    expect(formatDataRate(entity("0.5", "kbit/s"))).toBe("0.5 kbit/s");
    expect(formatDataRate(entity("12.4"))).toBe("12.40 MB/s");
    expect(formatDataRate(entity("0.05"))).toBe("50.0 kB/s");
    expect(formatDataRate(entity("0", "kbit/s"))).toBe("0 kbit/s");
    expect(formatDataRate(entity("unavailable", "kbit/s"))).toBe("--");
    expect(formatDataRate(undefined)).toBe("--");
  });

  it("scales a size entity and keeps its unit", () => {
    expect(formatDataSize(entity("27989.377024", "MB"))).toBe("28.0 GB");
    expect(formatDataSize(entity("512", "MB"))).toBe("512.0 MB");
    expect(formatDataSize(entity("unknown", "MB"))).toBeUndefined();
  });

  it("reads SMART text states and spin_state on disk health entities", async () => {
    const card = new UnraidStorageCard();
    card.setConfig({ type: "custom:unraid-management-agent-storage-card" });
    const hass = createMockHass();
    for (const id of Object.keys(hass.states)) {
      if (id.includes("_disk_")) delete hass.states[id];
    }
    const health = (disk: string, state: string, attributes: Record<string, unknown>) => {
      hass.states[`sensor.cube_disk_${disk}_health`] = {
        entity_id: `sensor.cube_disk_${disk}_health`,
        state,
        attributes,
        last_changed: "",
        last_updated: "",
      };
    };
    health("cache", "PASSED", { spin_state: "active", temperature: "41 °C" });
    health("parity", "UNKNOWN", { spin_state: "standby" });
    health("1", "FAILED", { spin_state: "active" });
    health("parity2", "DISK_NP_DSBL", {});
    card.hass = withMockRegistry(hass);
    document.body.appendChild(card);
    await card.updateComplete;

    const rows = [...card.shadowRoot!.querySelectorAll(".list-row")].map((row) => row.textContent ?? "");
    const row = (name: string) => rows.find((text) => text.includes(name) && !text.includes("Parity Status")) ?? "";
    expect(row("Cache")).toContain("Active");
    expect(row("Cache")).toContain("41°C");
    expect(row("Cache")).toContain("Healthy");
    expect(row("Parity")).toContain("Standby");
    expect(row("Parity")).toContain("Unknown");
    expect(row("Parity")).not.toContain("Healthy");
    expect(row("Parity 2")).toBe("");
    expect(row("Disk 1")).toContain("Error");
    expect(row("Disk 1")).not.toContain("Healthy");
    card.remove();
  });
});

describe("Fans card readings", () => {
  it("shows no reading instead of stopped when a fan has no value", async () => {
    const card = new UnraidFansCard();
    card.setConfig({ type: "custom:unraid-management-agent-fans-card" });
    const hass = createMockHass();
    hass.states["sensor.cube_fan_nct6793_fan5"] = {
      entity_id: "sensor.cube_fan_nct6793_fan5",
      state: "unknown",
      attributes: { unit_of_measurement: "RPM", friendly_name: "Cube Fan nct6793_fan5" },
      last_changed: "",
      last_updated: "",
    };
    card.hass = withMockRegistry(hass);
    document.body.appendChild(card);
    await card.updateComplete;
    const row = card.shadowRoot?.textContent?.replace(/\s+/g, " ") ?? "";
    expect(row).toContain("No reading");
    expect(row).not.toContain("unknown");
    card.remove();
  });
});

describe("Home Assistant locale formatting", () => {
  const locale = (overrides: Partial<FrontendLocaleData> = {}): FrontendLocaleData => ({
    language: "en",
    number_format: "language",
    time_format: "language",
    date_format: "language",
    first_weekday: "language",
    time_zone: "server",
    ...overrides,
  });

  it("formats numbers with each Home Assistant number_format", () => {
    const opts = { minimumFractionDigits: 2, maximumFractionDigits: 2 };
    expect(formatNumber(1234567.891, locale({ number_format: "comma_decimal" }), opts)).toBe("1,234,567.89");
    expect(formatNumber(1234567.891, locale({ number_format: "decimal_comma" }), opts)).toBe("1.234.567,89");
    expect(formatNumber(1234567.891, locale({ number_format: "space_comma" }), opts)).toMatch(/^1[\u00a0\u202f ]234[\u00a0\u202f ]567,89$/);
    expect(formatNumber(1234567.891, locale({ number_format: "quote_decimal" }), opts)).toMatch(/^1['\u2019]234['\u2019]567\.89$/);
    expect(formatNumber(1234567.891, locale({ number_format: "none", language: "de" }), opts)).toBe("1234567.89");
    expect(formatNumber(1234567.891, locale({ language: "de" }), opts)).toBe("1.234.567,89");
    expect(formatNumber(1234567.891, locale({ number_format: "system", language: "de" }), opts)).toBe(
      new Intl.NumberFormat(undefined, opts).format(1234567.891)
    );
  });

  it("defaults to at most two fraction digits like Home Assistant, including number_format none", () => {
    // HA's getDefaultFormatOptions: { maximumFractionDigits: 2, ...options }; "none" is en-US without grouping
    expect(formatNumber(1234.5678, locale({ number_format: "none", language: "de" }))).toBe("1234.57");
    expect(formatNumber(1234.5, locale({ number_format: "none", language: "de" }))).toBe("1234.5");
    expect(formatNumber(1234.5678, locale({ language: "de" }))).toBe("1.234,57");
    expect(formatNumber(0.125, locale({ number_format: "comma_decimal" }), { maximumFractionDigits: 3 })).toBe(
      "0.125"
    );
    expect(formatNumber(2, locale({ number_format: "comma_decimal" }), { minimumFractionDigits: 3 })).toBe("2.000");
  });

  it("formats data rates and sizes with the user's decimal separator", () => {
    const entity = (state: string, unit?: string) => ({
      entity_id: "sensor.x",
      state,
      attributes: unit ? { unit_of_measurement: unit } : {},
      last_changed: "",
      last_updated: "",
    });
    const de = locale({ language: "de" });
    expect(formatDataRate(entity("316.84", "kbit/s"), de)).toBe("316,8 kbit/s");
    expect(formatDataRate(entity("2500", "kbit/s"), de)).toBe("2,50 Mbit/s");
    expect(formatDataRate(entity("12.4", "MiB/s"), de)).toBe("12,40 MiB/s");
    expect(formatDataRate(entity("0", "kbit/s"), de)).toBe("0 kbit/s");
    expect(formatDataRate(entity("unavailable", "kbit/s"), de)).toBe("--");
    expect(formatDataRate(entity("Infinity", "kbit/s"), de)).toBe("--");
    expect(formatDataSize(entity("27989.377024", "MB"), de)).toBe("28,0 GB");
    expect(formatDataSize(entity("2500000", "TB"), de)).toBe("2.500,0 PB");
    expect(formatDataSize(entity("1234.5", "GiB"), de)).toBe("1.234,5 GiB");
    expect(formatDataSize(entity("1234.5"), de)).toBe("1.234,5");
    expect(formatDataSize(entity("unknown", "MB"), de)).toBeUndefined();
    expect(formatDataSize(entity("12.5", "MB"), locale({ number_format: "comma_decimal", language: "de" }))).toBe(
      "12.5 MB"
    );
  });

  it("formats timestamps with the user's time_format and time zone", () => {
    const ts = "2026-01-13T15:16:00Z";
    const utc = (o: Partial<FrontendLocaleData>) => formatFriendlyDateTime(ts, locale(o), "UTC");
    expect(utc({ time_format: "12" })).toMatch(/^Jan 13, 2026, 3:16\s?PM$/);
    expect(utc({ time_format: "24" })).toBe("Jan 13, 2026, 15:16");
    expect(utc({ language: "en-US" })).toMatch(/3:16\s?PM$/);
    expect(utc({ language: "en-GB" })).toBe("13 Jan 2026, 15:16");
    expect(utc({ language: "de" })).toBe("13. Jan. 2026, 15:16");
    expect(utc({ language: "de", time_format: "12" })).toMatch(/3:16\sPM$/);
    expect(formatFriendlyDateTime(ts, locale({ time_format: "24" }), "America/New_York")).toBe(
      "Jan 13, 2026, 10:16"
    );
    const browserHour12 = new Intl.DateTimeFormat(undefined, { hour: "numeric" }).resolvedOptions().hour12;
    expect(/[AP]M$/.test(utc({ language: "de", time_format: "system" }))).toBe(Boolean(browserHour12));
  });

  it("uses the browser time zone for time_zone local or a bad server zone", () => {
    const ts = "2026-01-13T15:16:00Z";
    const browserZone = Intl.DateTimeFormat().resolvedOptions().timeZone;
    const inBrowserZone = formatFriendlyDateTime(ts, locale({ time_format: "24" }), browserZone);
    expect(formatFriendlyDateTime(ts, locale({ time_format: "24", time_zone: "local" }), "Pacific/Kiritimati")).toBe(
      inBrowserZone
    );
    expect(formatFriendlyDateTime(ts, locale({ time_format: "24" }), "Not/AZone")).toBe(inBrowserZone);
    expect(formatFriendlyDateTime(ts, locale({ time_format: "24" }))).toBe(inBrowserZone);
  });

  it("keeps unavailable and non-date timestamp states readable", () => {
    expect(formatFriendlyDateTime(undefined, locale())).toBe("--");
    expect(formatFriendlyDateTime("unavailable", locale())).toBe("--");
    expect(formatFriendlyDateTime("unknown")).toBe("--");
    expect(formatFriendlyDateTime("Never", locale())).toBe("Never");
    expect(formatFriendlyDateTime("2026-99-99T00:00:00Z", locale())).toBe("2026-99-99T00:00:00Z");
    expect(formatFriendlyDateTime("2026-01-13T15:16:00Z")).toContain("2026");
  });

  async function renderWithLocale(card: any, hass: HomeAssistant, userLocale: FrontendLocaleData): Promise<string> {
    card.setConfig({ type: "test" });
    card.hass = { ...withMockRegistry(hass), locale: userLocale, config: { time_zone: "UTC" } };
    document.body.appendChild(card);
    await card.updateComplete;
    const text = card.shadowRoot?.textContent ?? "";
    document.body.removeChild(card);
    return text;
  }

  const sensor = (id: string, state: string, attributes: Record<string, unknown> = {}) => ({
    entity_id: id,
    state,
    attributes,
    last_changed: "",
    last_updated: "",
  });

  it("network and server cards format transfer rates with hass.locale", async () => {
    const de = locale({ language: "de" });
    expect(await renderWithLocale(new UnraidNetworkCard(), createMockHass(), de)).toContain("12,40 MB/s");
    expect(await renderWithLocale(new UnraidServerCard(), createMockHass(), de)).toContain("12,40 MB/s");
  });

  it("maintenance and storage cards format parity dates and flash size with hass.locale", async () => {
    const hass = createMockHass();
    hass.states["sensor.cube_last_parity_check"] = sensor("sensor.cube_last_parity_check", "2026-01-13T15:16:00Z", {
      result: "Completed",
    });
    hass.states["sensor.cube_next_parity_check"] = sensor("sensor.cube_next_parity_check", "2026-02-01T21:05:00Z");
    hass.states["sensor.cube_flash_free_space"] = sensor("sensor.cube_flash_free_space", "1500.5", {
      unit_of_measurement: "MB",
    });
    const twelve = await renderWithLocale(new UnraidMaintenanceCard(), hass, locale({ time_format: "12" }));
    expect(twelve).toMatch(/Jan 13, 2026, 3:16\sPM/);
    expect(twelve).toMatch(/Feb 1, 2026, 9:05\sPM/);
    const german = await renderWithLocale(new UnraidMaintenanceCard(), hass, locale({ language: "de" }));
    expect(german).toContain("13. Jan. 2026, 15:16");
    expect(german).toContain("1,5 GB");
    const storage = await renderWithLocale(new UnraidStorageCard(), hass, locale({ time_format: "24" }));
    expect(storage).toContain("Last check: Jan 13, 2026, 15:16");
  });

  it("formats state values like Home Assistant numeric states", () => {
    const de = locale({ language: "de" });
    expect(formatStateValue("1234.50", de)).toBe("1.234,50");
    expect(formatStateValue(" 7 ", de)).toBe("7");
    expect(formatStateValue(1.239, de)).toBe("1,24");
    expect(formatStateValue("Online", de)).toBe("Online");
    expect(formatStateValue("unavailable", de)).toBeUndefined();
    expect(formatStateValue(Number.NaN, de)).toBeUndefined();
    expect(formatStateValue(undefined, de)).toBeUndefined();
    expect(formatLinkSpeed(100, de)).toBe("100 Mbps");
    expect(formatLinkSpeed(10000, de)).toBe("10 Gbps");
  });

  it("docker card formats container CPU and memory with hass.locale", async () => {
    const hass = createMockHass();
    hass.states["sensor.cube_docker_container_plex_cpu"] = sensor("sensor.cube_docker_container_plex_cpu", "12.3456", {
      unit_of_measurement: "%",
    });
    hass.states["sensor.cube_docker_container_plex_memory_usage"] = sensor(
      "sensor.cube_docker_container_plex_memory_usage",
      "1536.5",
      { unit_of_measurement: "MB" }
    );
    hass.entities = {
      "sensor.cube_docker_container_plex_cpu": {
        entity_id: "sensor.cube_docker_container_plex_cpu",
        device_id: "dev_1",
        platform: "unraid_management_agent",
        translation_key: "container_cpu",
      },
      "sensor.cube_docker_container_plex_memory_usage": {
        entity_id: "sensor.cube_docker_container_plex_memory_usage",
        device_id: "dev_1",
        platform: "unraid_management_agent",
        translation_key: "container_memory_usage",
      },
    };
    const card = new UnraidDockerCard();
    (card as any)._viewMode = "list";
    const text = await renderWithLocale(card, hass, locale({ language: "de" }));
    expect(text).toContain("12,35% CPU");
    expect(text).toContain("1,5 GB");
  });

  it("UPS card formats power, output voltage and energy with hass.locale", async () => {
    const hass = createMockHass();
    hass.states["sensor.cube_ups_power"] = sensor("sensor.cube_ups_power", "1234.5", { unit_of_measurement: "W" });
    hass.states["sensor.cube_ups_output_voltage"] = sensor("sensor.cube_ups_output_voltage", "230.4", {
      unit_of_measurement: "V",
    });
    hass.states["sensor.cube_ups_energy"] = sensor("sensor.cube_ups_energy", "1.25", { unit_of_measurement: "kWh" });
    const de = locale({ language: "de" });
    const text = await renderWithLocale(new UnraidUpsCard(), hass, de);
    expect(text).toContain("1.234,5 W");
    expect(text).toContain("230,4 V");
    // Energy takes the voltage's place when the UPS reports no output voltage
    delete hass.states["sensor.cube_ups_output_voltage"];
    expect(await renderWithLocale(new UnraidUpsCard(), hass, de)).toContain("1,25 kWh");
  });

  it("server and network cards format temperature, power and link speed with hass.locale", async () => {
    const hass = createMockHass();
    hass.states["sensor.cube_cpu_temperature"] = sensor("sensor.cube_cpu_temperature", "45.5", {
      unit_of_measurement: "°C",
    });
    hass.states["sensor.cube_cpu_power"] = sensor("sensor.cube_cpu_power", "65.25", { unit_of_measurement: "W" });
    hass.states["sensor.cube_network_eth0_speed"] = sensor("sensor.cube_network_eth0_speed", "2500", {
      unit_of_measurement: "Mbps",
    });
    // Without transfer rates the server card shows the link speed instead
    delete hass.states["sensor.cube_network_eth0_rx_throughput"];
    delete hass.states["sensor.cube_network_eth0_tx_throughput"];
    const de = locale({ language: "de" });
    const server = await renderWithLocale(new UnraidServerCard(), hass, de);
    expect(server).toContain("45,5°C");
    expect(server).toContain("65,25W");
    expect(server).toContain("2,5 Gbps");
    expect(await renderWithLocale(new UnraidNetworkCard(), hass, de)).toContain("2,5 Gbps");
  });

  it("unassigned devices card formats size and temperature with hass.locale", async () => {
    const hass = createMockHass();
    hass.states["sensor.cube_unassigned_device_dev1_size"] = sensor("sensor.cube_unassigned_device_dev1_size", "1234.5", {
      unit_of_measurement: "GB",
      filesystem: "exfat",
    });
    hass.states["sensor.cube_unassigned_device_dev1_temperature"] = sensor(
      "sensor.cube_unassigned_device_dev1_temperature",
      "38.5"
    );
    const text = await renderWithLocale(new UnraidUnassignedDevicesCard(), hass, locale({ language: "de" }));
    expect(text).toContain("1.234,5 GB");
    expect(text).toContain("38,5°C");
  });

  it("storage card formats disk temperatures with hass.locale digits", async () => {
    const hass = createMockHass();
    for (const id of Object.keys(hass.states)) {
      if (id.includes("_disk_")) delete hass.states[id];
    }
    hass.states["sensor.cube_disk_cache_health"] = sensor("sensor.cube_disk_cache_health", "PASSED", {
      spin_state: "active",
      temperature: "41.5 °C",
    });
    hass.states["sensor.cube_disk_disk1_usage"] = sensor("sensor.cube_disk_disk1_usage", "50", {
      spin_state: "active",
      temperature: 39.5,
    });
    hass.states["sensor.cube_disk_disk2_usage"] = sensor("sensor.cube_disk_disk2_usage", "50", { spin_state: "active" });
    hass.states["sensor.cube_disk_disk2_temperature"] = sensor("sensor.cube_disk_disk2_temperature", "38.5");
    // Rows show whole degrees; Persian uses its own digits
    const text = await renderWithLocale(new UnraidStorageCard(), hass, locale({ language: "fa" }));
    expect(text).toContain("۴۲°C");
    expect(text).toContain("۴۰°C");
    expect(text).toContain("۳۹°C");
  });

  it("ZFS and GPU cards format decimal sizes and energy with hass.locale", async () => {
    const hass = createMockHass();
    hass.states["sensor.cube_zfs_arc_configured_max"] = sensor("sensor.cube_zfs_arc_configured_max", String(1.5 * 1024 ** 3));
    const de = locale({ language: "de" });
    expect(await renderWithLocale(new UnraidZfsCard(), hass, de)).toContain("Max: 1,5 GB");
    hass.states["sensor.cube_gpu_0_energy"] = sensor("sensor.cube_gpu_0_energy", "1.256");
    hass.states["sensor.cube_gpu_0_power"] = sensor("sensor.cube_gpu_0_power", "9");
    expect(await renderWithLocale(new UnraidGpuCard(), hass, de)).toContain("1,26 kWh");
  });

  it("falls back to the browser locale when hass.locale is missing or invalid", () => {
    const opts = { minimumFractionDigits: 1, maximumFractionDigits: 1 };
    const browser = new Intl.NumberFormat(undefined, opts).format(12.34);
    expect(formatNumber(12.34, undefined, opts)).toBe(browser);
    expect(formatNumber(12.34, locale({ language: "not a locale!" }), opts)).toBe(browser);
    const bad = locale({ language: "not a locale!", time_format: "24" });
    expect(formatFriendlyDateTime("2026-01-13T15:16:00Z", bad, "UTC")).toContain("15:16");
    const browserHour12 = new Intl.DateTimeFormat(undefined, { hour: "numeric" }).resolvedOptions().hour12;
    const badLanguage = locale({ language: "not a locale!", time_zone: "server" });
    expect(/[ap]\.?m\.?$/i.test(formatFriendlyDateTime("2026-01-13T15:16:00Z", badLanguage, "Not/AZone"))).toBe(
      Boolean(browserHour12)
    );
  });

  it("keeps formatting correctly after many distinct formats", () => {
    for (let digits = 0; digits < 70; digits += 1) {
      const text = formatNumber(1.5, locale({ number_format: "comma_decimal" }), {
        minimumFractionDigits: digits,
        maximumFractionDigits: digits,
      });
      expect(text).toBe(digits === 0 ? "2" : `1.5${"0".repeat(digits - 1)}`);
    }
  });
});

describe("Operational health and array degradation indicators (#364)", () => {
  it("renders Array Degraded badge and breakdown row in UnraidStorageCard when array_degraded is on", async () => {
    const card = new UnraidStorageCard();
    card.setConfig({ type: "custom:unraid-management-agent-storage-card" });
    const mockHass = createMockHass();
    mockHass.states["binary_sensor.cube_array_degraded"] = {
      entity_id: "binary_sensor.cube_array_degraded",
      state: "on",
      attributes: {
        friendly_name: "Cube Array Degraded",
        device_class: "problem",
        num_disabled_disks: 1,
        num_invalid_disks: 1,
        num_missing_disks: 1,
        num_unmountable_disks: 1,
        fs_state: "Started",
      },
      last_changed: "",
      last_updated: "",
    };
    card.hass = withMockRegistry(mockHass);
    document.body.appendChild(card);
    await card.updateComplete;

    const text = card.shadowRoot?.textContent ?? "";
    expect(text).toContain("Array Degraded");
    expect(text).toContain("1 disabled");
    expect(text).toContain("1 invalid");
    expect(text).toContain("1 missing");
    expect(text).toContain("1 unmountable");
    expect(text).toContain("FS: Started");

    let moreInfoEntityId: string | undefined;
    card.addEventListener("hass-more-info", ((e: CustomEvent) => {
      moreInfoEntityId = e.detail?.entityId;
    }) as EventListener);
    const degradedRow = card.shadowRoot?.querySelector(
      'button[data-health-alert="array_degraded"]'
    ) as HTMLButtonElement | null;
    expect(degradedRow).not.toBeNull();
    degradedRow!.click();
    expect(moreInfoEntityId).toBe("binary_sensor.cube_array_degraded");

    document.body.removeChild(card);
  });

  it("hides Array Degraded indicator in UnraidStorageCard when array_degraded is off or unavailable", async () => {
    for (const state of ["off", "unavailable"]) {
      const card = new UnraidStorageCard();
      card.setConfig({ type: "custom:unraid-management-agent-storage-card" });
      const mockHass = createMockHass();
      mockHass.states["binary_sensor.cube_array_degraded"] = {
        entity_id: "binary_sensor.cube_array_degraded",
        state,
        attributes: { device_class: "problem" },
        last_changed: "",
        last_updated: "",
      };
      card.hass = withMockRegistry(mockHass);
      document.body.appendChild(card);
      await card.updateComplete;

      expect(card.shadowRoot?.textContent ?? "").not.toContain("Array Degraded");
      document.body.removeChild(card);
    }
  });

  it("renders Safe Mode, Config Error, and Array Degraded indicators in UnraidServerCard when on", async () => {
    const card = new UnraidServerCard();
    card.setConfig({ type: "custom:unraid-management-agent-server-card" });
    const mockHass = createMockHass();
    delete mockHass.states["sensor.cube_notifications_unread_alert"];
    mockHass.states["binary_sensor.cube_safe_mode"] = {
      entity_id: "binary_sensor.cube_safe_mode",
      state: "on",
      attributes: { device_class: "problem", start_mode: "Normal" },
      last_changed: "",
      last_updated: "",
    };
    mockHass.states["binary_sensor.cube_config_problem"] = {
      entity_id: "binary_sensor.cube_config_problem",
      state: "on",
      attributes: {
        device_class: "problem",
        config_error: "invalid",
        start_mode: "Normal",
      },
      last_changed: "",
      last_updated: "",
    };
    mockHass.states["binary_sensor.cube_array_degraded"] = {
      entity_id: "binary_sensor.cube_array_degraded",
      state: "on",
      attributes: { device_class: "problem", num_disabled_disks: 1 },
      last_changed: "",
      last_updated: "",
    };
    card.hass = withMockRegistry(mockHass);
    document.body.appendChild(card);
    await card.updateComplete;

    const text = card.shadowRoot?.textContent ?? "";
    expect(text).toContain("Safe Mode");
    expect(text).toContain("Config Error");
    expect(text).toContain("Array Degraded");
    expect(text).not.toContain("Normal • Healthy");

    let moreInfoEntityId: string | undefined;
    card.addEventListener("hass-more-info", ((e: CustomEvent) => {
      moreInfoEntityId = e.detail?.entityId;
    }) as EventListener);
    const healthBtn = card.shadowRoot?.querySelector(
      'button[data-health-summary]'
    ) as HTMLButtonElement | null;
    expect(healthBtn).not.toBeNull();
    healthBtn!.click();
    expect(moreInfoEntityId).toBe("binary_sensor.cube_config_problem");

    document.body.removeChild(card);
  });

  it("keeps Normal • Healthy in UnraidServerCard when health problem sensors are off or unavailable", async () => {
    for (const state of ["off", "unavailable"]) {
      const card = new UnraidServerCard();
      card.setConfig({ type: "custom:unraid-management-agent-server-card" });
      const mockHass = createMockHass();
      mockHass.states["binary_sensor.cube_safe_mode"] = {
        entity_id: "binary_sensor.cube_safe_mode",
        state,
        attributes: { device_class: "problem" },
        last_changed: "",
        last_updated: "",
      };
      mockHass.states["binary_sensor.cube_config_problem"] = {
        entity_id: "binary_sensor.cube_config_problem",
        state,
        attributes: { device_class: "problem" },
        last_changed: "",
        last_updated: "",
      };
      mockHass.states["binary_sensor.cube_array_degraded"] = {
        entity_id: "binary_sensor.cube_array_degraded",
        state,
        attributes: { device_class: "problem" },
        last_changed: "",
        last_updated: "",
      };
      card.hass = withMockRegistry(mockHass);
      document.body.appendChild(card);
      await card.updateComplete;

      const text = card.shadowRoot?.textContent ?? "";
      expect(text).toContain("Normal • Healthy");
      expect(text).not.toContain("Safe Mode");
      expect(text).not.toContain("Config Error");
      expect(text).not.toContain("Array Degraded");
      document.body.removeChild(card);
    }
  });
});
