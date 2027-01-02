import { LitElement, html, nothing, type PropertyValues, type TemplateResult } from "lit";
import { type CardConfig } from "./config";
import { dashboardCardStyles } from "./dashboard-cards-styles";
import {
  fireEvent,
  type DeviceRegistryEntry,
  type FrontendLocaleData,
  type FullEntityRegistryEntry,
  type HassEntity,
  type HomeAssistant,
} from "./ha-types";
import { iconTemplate } from "./icons";

const UNAVAILABLE_STATES = ["unavailable", "unknown", "none", "--", ""];

// Building Intl formatters is comparatively expensive and cards re-render on
// every state change, so reuse them. Distinct (locale, options) combinations
// are few; the cap only guards against unbounded growth.
const FORMATTER_CACHE_LIMIT = 64;
const numberFormatters = new Map<string, Intl.NumberFormat>();
const dateTimeFormatters = new Map<string, Intl.DateTimeFormat>();

function cachedFormatter<T>(
  cache: Map<string, T>,
  key: string,
  create: () => T,
  fallback: () => T
): T {
  let formatter = cache.get(key);
  if (formatter) return formatter;
  try {
    formatter = create();
  } catch {
    // Invalid language tags or time zones throw RangeError; use browser defaults.
    formatter = fallback();
  }
  if (cache.size >= FORMATTER_CACHE_LIMIT) cache.clear();
  cache.set(key, formatter);
  return formatter;
}

/**
 * Pick the Intl locale for a Home Assistant `number_format`, exactly as HA
 * frontend's `numberFormatToLocale` does.
 */
function numberFormatLocale(locale?: FrontendLocaleData): string | string[] | undefined {
  if (!locale) return undefined;
  switch (locale.number_format) {
    case "comma_decimal":
      return ["en-US", "en"];
    case "decimal_comma":
      return ["de", "es", "it"];
    case "space_comma":
      return ["fr", "sv", "cs"];
    case "quote_decimal":
      return ["de-CH"];
    case "system":
      return undefined;
    case "none":
      return "en-US";
    default:
      return locale.language;
  }
}

/**
 * Format a number with the user's Home Assistant `number_format` and language,
 * falling back to the browser locale when `hass.locale` is unavailable.
 *
 * Like HA frontend's `formatNumber`, at most two fraction digits are shown
 * unless `options` say otherwise, and `number_format: "none"` is en-US
 * without grouping.
 */
export function formatNumber(
  value: number,
  locale?: FrontendLocaleData,
  options: Intl.NumberFormatOptions = {}
): string {
  const intlLocale = numberFormatLocale(locale);
  const intlOptions: Intl.NumberFormatOptions = {
    // Never below an explicit minimum, which would make Intl throw
    maximumFractionDigits: Math.max(2, options.minimumFractionDigits ?? 0),
    ...options,
    ...(locale?.number_format === "none" ? { useGrouping: false } : {}),
  };
  return cachedFormatter(
    numberFormatters,
    JSON.stringify([intlLocale, intlOptions]),
    () => new Intl.NumberFormat(intlLocale, intlOptions),
    () => new Intl.NumberFormat(undefined, intlOptions)
  ).format(value);
}

const RATE_UNITS: Record<string, [number, readonly string[]]> = {
  "bit/s": [1, ["bit/s", "kbit/s", "Mbit/s", "Gbit/s"]],
  "kbit/s": [1e3, ["bit/s", "kbit/s", "Mbit/s", "Gbit/s"]],
  "Mbit/s": [1e6, ["bit/s", "kbit/s", "Mbit/s", "Gbit/s"]],
  "Gbit/s": [1e9, ["bit/s", "kbit/s", "Mbit/s", "Gbit/s"]],
  "B/s": [1, ["B/s", "kB/s", "MB/s", "GB/s"]],
  "kB/s": [1e3, ["B/s", "kB/s", "MB/s", "GB/s"]],
  "MB/s": [1e6, ["B/s", "kB/s", "MB/s", "GB/s"]],
  "GB/s": [1e9, ["B/s", "kB/s", "MB/s", "GB/s"]],
};

/** Fixed fraction digits, as the previous `toFixed(digits)` output used. */
function fixedDigits(digits: number): Intl.NumberFormatOptions {
  return { minimumFractionDigits: digits, maximumFractionDigits: digits };
}

/** Read a finite numeric entity state, or undefined when unavailable. */
function numericState(entity?: HassEntity): { value: number; raw: string } | undefined {
  const raw = entity?.state?.toLowerCase().trim();
  if (raw === undefined || UNAVAILABLE_STATES.includes(raw)) return undefined;
  const value = parseFloat(raw);
  return Number.isFinite(value) ? { value, raw } : undefined;
}

/** Number of decimals written in a numeric state such as "1234.50". */
function decimalsIn(raw: string): number {
  return Math.min(/\.(\d+)/.exec(raw)?.[1]?.length ?? 0, 20);
}

/**
 * Format a numeric state or attribute value as Home Assistant formats
 * numeric states: numbers follow the user's `hass.locale`, and strings keep
 * the decimals they were written with. Non-numeric text is returned as is,
 * and missing or unavailable values give undefined.
 */
export function formatStateValue(
  value: string | number | null | undefined,
  locale?: FrontendLocaleData
): string | undefined {
  if (value === null || value === undefined) return undefined;
  if (typeof value === "number") return Number.isFinite(value) ? formatNumber(value, locale) : undefined;
  const raw = value.trim();
  if (UNAVAILABLE_STATES.includes(raw.toLowerCase())) return undefined;
  const num = Number(raw);
  return Number.isFinite(num) ? formatNumber(num, locale, fixedDigits(decimalsIn(raw))) : raw;
}

/**
 * Format a link speed reported in Mbit/s as "N Mbps", or "N Gbps" from
 * 1000 Mbit/s, with the user's `hass.locale`.
 */
export function formatLinkSpeed(mbps: number, locale?: FrontendLocaleData): string {
  return mbps >= 1000 ? `${formatNumber(mbps / 1000, locale)} Gbps` : `${formatNumber(mbps, locale)} Mbps`;
}

/**
 * Format a data rate entity using the unit it reports, scaled to a readable
 * size. Entities without a unit are treated as MB/s. Numbers follow the
 * user's `hass.locale` when given.
 */
export function formatDataRate(entity?: HassEntity, locale?: FrontendLocaleData): string {
  const parsed = numericState(entity);
  if (!parsed) return "--";
  const { value } = parsed;
  const unit = String(entity?.attributes?.unit_of_measurement ?? "MB/s");
  const known = RATE_UNITS[unit];
  if (!known) return `${formatNumber(value, locale, fixedDigits(2))} ${unit}`;
  const [factor, scale] = known;
  if (value <= 0) return `${formatNumber(0, locale)} ${scale[1]}`;
  const base = value * factor;
  const step = Math.max(1, Math.min(scale.length - 1, Math.floor(Math.log10(base) / 3)));
  const scaled = base / 10 ** (step * 3);
  return `${formatNumber(scaled, locale, fixedDigits(step === 1 ? 1 : 2))} ${scale[step]}`;
}

/**
 * Format a data size entity in its reported unit, moving up to GB or TB when
 * the number would otherwise be hard to read. Numbers follow the user's
 * `hass.locale` when given.
 */
export function formatDataSize(
  entity?: HassEntity,
  locale?: FrontendLocaleData,
  defaultUnit = ""
): string | undefined {
  const parsed = numericState(entity);
  if (!parsed) return undefined;
  const { value, raw } = parsed;
  const units = ["B", "kB", "MB", "GB", "TB", "PB"];
  const unit = String(entity?.attributes?.unit_of_measurement || defaultUnit);
  let index = units.indexOf(unit);
  if (index < 0) {
    const text = formatNumber(value, locale, fixedDigits(decimalsIn(raw)));
    return unit ? `${text} ${unit}` : text;
  }
  let scaled = value;
  while (scaled >= 1000 && index < units.length - 1) {
    scaled /= 1000;
    index += 1;
  }
  return `${formatNumber(scaled, locale, fixedDigits(1))} ${units[index]}`;
}

/**
 * Whether to show 12-hour time, exactly as HA frontend's `useAmPm`: the
 * "language" and "system" settings ask Intl what that locale prefers.
 */
function useAmPm(locale: FrontendLocaleData): boolean {
  if (locale.time_format === "language" || locale.time_format === "system") {
    const testLanguage = locale.time_format === "language" ? locale.language : undefined;
    return Boolean(
      cachedFormatter(
        dateTimeFormatters,
        JSON.stringify(["hour12", testLanguage]),
        () => new Intl.DateTimeFormat(testLanguage, { hour: "numeric" }),
        () => new Intl.DateTimeFormat(undefined, { hour: "numeric" })
      ).resolvedOptions().hour12
    );
  }
  return locale.time_format === "12";
}

/**
 * Pick the display time zone like HA frontend's `resolveTimeZone`: the
 * browser's zone for "local", otherwise the server's when it is known.
 */
function displayTimeZone(locale: FrontendLocaleData, serverTimeZone?: string): string | undefined {
  return locale.time_zone === "server" && serverTimeZone ? serverTimeZone : undefined;
}

function dateTimeFormatter(locale?: FrontendLocaleData, serverTimeZone?: string): Intl.DateTimeFormat {
  const base: Intl.DateTimeFormatOptions = {
    year: "numeric",
    month: "short",
    day: "numeric",
    minute: "2-digit",
  };
  if (!locale) {
    // Browser defaults, like HA's `formatDateTimeWithBrowserDefaults`.
    const browserDefaults = () => new Intl.DateTimeFormat(undefined, { ...base, hour: "2-digit" });
    return cachedFormatter(dateTimeFormatters, "browser", browserDefaults, browserDefaults);
  }
  const amPm = useAmPm(locale);
  const options: Intl.DateTimeFormatOptions = {
    ...base,
    hour: amPm ? "numeric" : "2-digit",
    hourCycle: amPm ? "h12" : "h23",
  };
  const timeZone = displayTimeZone(locale, serverTimeZone);
  return cachedFormatter(
    dateTimeFormatters,
    JSON.stringify([locale.language, amPm, timeZone]),
    () => new Intl.DateTimeFormat(locale.language, { ...options, timeZone }),
    () => {
      // Drop whichever of language or time zone is invalid, keeping the other.
      for (const [lang, zone] of [
        [locale.language, undefined],
        [undefined, timeZone],
      ] as const) {
        try {
          return new Intl.DateTimeFormat(lang, { ...options, timeZone: zone });
        } catch {
          // Try the next combination.
        }
      }
      return new Intl.DateTimeFormat(undefined, options);
    }
  );
}

/**
 * Format a timestamp like HA's short date-time with year (e.g.
 * "Jan 13, 2026, 15:16" or "Jan 13, 2026, 3:16 PM"), following the user's
 * `hass.locale` language, `time_format` and `time_zone`. Without a locale,
 * the browser's own date and time conventions are used.
 */
export function formatFriendlyDateTime(
  value: string | undefined,
  locale?: FrontendLocaleData,
  serverTimeZone?: string
): string {
  if (!value || value === "unavailable" || value === "unknown") return "--";
  if (value.includes("T") || /^\d{4}-\d{2}-\d{2}/.test(value)) {
    const d = new Date(value);
    if (!isNaN(d.getTime())) return dateTimeFormatter(locale, serverTimeZone).format(d);
  }
  return value;
}

export abstract class BaseUnraidCard extends LitElement {
  static override styles = dashboardCardStyles;
  static editorTag = "";

  static async getConfigElement(this: {
    editorTag: string;
  }): Promise<HTMLElement> {
    return document.createElement(this.editorTag);
  }

  static getStubConfig(hass?: HomeAssistant): Record<string, unknown> {
    const server = Object.values(hass?.devices ?? {}).find(
      (device) =>
        !device.via_device_id &&
        !device.parent_device_id &&
        device.identifiers?.some(([domain]) => domain === "unraid_management_agent")
    );
    return server ? { server: server.id } : {};
  }

  static override properties = {
    hass: { attribute: false },
    config: { attribute: false },
  };

  declare hass?: HomeAssistant;
  declare config: CardConfig;
  private _agentStates?: Record<string, HassEntity>;
  private _agentStatesHass?: HomeAssistant;
  private _agentStatesConfig?: CardConfig;
  private _registryCache?: {
    entities: HomeAssistant["entities"];
    devices: HomeAssistant["devices"];
    callWS: HomeAssistant["callWS"];
    entries?: FullEntityRegistryEntry[];
  };
  private _registryRequest = 0;

  constructor() {
    super();
    this.config = { type: "" };
  }

  protected slugifyDeviceName(name: string): string {
    return name
      .normalize("NFKD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "_")
      .replace(/^_+|_+$/g, "");
  }

  /** Format a display label without changing discovery or legacy fallbacks. */
  protected entityName(entity: HassEntity, fallback: string): string {
    try {
      if (typeof this.hass?.formatEntityName === "function") {
        const name = this.hass.formatEntityName(entity);
        if (typeof name === "string" && name.trim()) return name;
      }
    } catch {
      // Older HA versions and preview contexts may not support the formatter.
    }
    return fallback;
  }

  override willUpdate(changedProperties: PropertyValues<this>): void {
    super.willUpdate(changedProperties);
    this._agentStates = undefined;
    if (changedProperties.has("config")) {
      if (this.config.embedded) {
        this.setAttribute("embedded", "");
      } else {
        this.removeAttribute("embedded");
      }
    }
  }

  setConfig(config: CardConfig | Omit<CardConfig, "type">): void {
    if (
      !config || typeof config !== "object" || Array.isArray(config) ||
      (config.type !== undefined && typeof config.type !== "string")
    ) {
      throw new Error("Invalid card configuration");
    }
    this.config = { type: "", ...config };
    if (this.config.embedded) {
      this.setAttribute("embedded", "");
    } else {
      this.removeAttribute("embedded");
    }
  }

  getCardSize(): number {
    return 4;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6 };
  }

  /** Get all Unraid server devices registered in Home Assistant */
  protected getUnraidDevices(): DeviceRegistryEntry[] {
    if (!this.hass?.devices) return [];
    return Object.values(this.hass.devices).filter(
      (device) =>
        // Child devices (GPUs, storage) of a server, and the Docker and VMs
        // devices (linked to their server) with their child devices
        // (containers, VMs), are not servers
        !device.via_device_id &&
        !device.parent_device_id &&
        this.isUnraidDevice(device)
    );
  }

  /** Whether a device was registered by this integration */
  protected isUnraidDevice(device: DeviceRegistryEntry): boolean {
    return (
      device.identifiers?.some(
        ([domain]) => domain === "unraid_management_agent"
      ) ?? false
    );
  }


  /** Resolve the active Unraid device based on config or default */
  protected getActiveDevice(): DeviceRegistryEntry | undefined {
    const devices = this.getUnraidDevices();
    if (devices.length === 0) return undefined;

    if (this.config.server) {
      const match = devices.find(
        (d) =>
          d.id === this.config.server ||
          d.name?.toLowerCase() === this.config.server?.toLowerCase() ||
          d.name_by_user?.toLowerCase() === this.config.server?.toLowerCase()
      );
      if (match) return match;
    }
    return this.config.server ? undefined : devices[0];
  }

  /** Only expose entities owned by the selected Agent server and its devices. */
  protected get agentStates(): Record<string, HassEntity> {
    if (
      this._agentStates && this._agentStatesHass === this.hass &&
      this._agentStatesConfig === this.config
    ) return this._agentStates;
    const server = this.getActiveDevice();
    if (!server || !this.hass?.entities) return {};
    const deviceIds = this.getServerDeviceIds(server.id);
    this._agentStatesHass = this.hass;
    this._agentStatesConfig = this.config;
    this._agentStates = Object.fromEntries(
      Object.entries(this.hass.states).filter(([entityId]) => {
        const entry = this.hass?.entities?.[entityId];
        return (
          entry?.platform === "unraid_management_agent" &&
          !!entry.device_id &&
          deviceIds.has(entry.device_id)
        );
      })
    );
    return this._agentStates;
  }

  override connectedCallback(): void {
    super.connectedCallback();
    this.requestUpdate();
  }

  override disconnectedCallback(): void {
    super.disconnectedCallback();
    this._registryRequest += 1;
    this._registryCache = undefined;
  }

  /** Fetch full registry evidence on demand; undefined means unknown or loading. */
  protected getServerRegistryEntries(): FullEntityRegistryEntry[] | undefined {
    const hass = this.hass;
    if (!hass || !this.isConnected) return undefined;
    let cache = this._registryCache;
    if (
      !cache ||
      cache.entities !== hass.entities ||
      cache.devices !== hass.devices ||
      cache.callWS !== hass.callWS
    ) {
      cache = {
        entities: hass.entities,
        devices: hass.devices,
        callWS: hass.callWS,
      };
      this._registryCache = cache;
      const request = ++this._registryRequest;
      if (hass.callWS) void this.fetchRegistryEntries(hass, cache, request);
    }
    const server = this.getActiveDevice();
    if (!cache.entries || !server) return undefined;
    const deviceIds = this.getServerDeviceIds(server.id);
    return cache.entries.filter((entry) =>
      entry.platform === "unraid_management_agent" &&
      !!entry.device_id && deviceIds.has(entry.device_id)
    );
  }

  private async fetchRegistryEntries(
    hass: HomeAssistant,
    cache: NonNullable<BaseUnraidCard["_registryCache"]>,
    request: number,
  ): Promise<void> {
    let entries: FullEntityRegistryEntry[] | undefined;
    try {
      entries = await hass.callWS!<FullEntityRegistryEntry[]>({
        type: "config/entity_registry/list",
      });
    } catch {
      // Permissions or connection failures leave registry status unknown.
    }
    if (
      !this.isConnected ||
      request !== this._registryRequest ||
      cache.entities !== this.hass?.entities ||
      cache.devices !== this.hass?.devices ||
      cache.callWS !== this.hass?.callWS
    )
      return;
    cache.entries = entries;
    this.requestUpdate();
  }

  /**
   * IDs of the server device and this integration's devices under it: its
   * child devices (GPUs, storage), its Docker and VMs devices (linked to it)
   * and their child devices (containers and VMs). Devices of other
   * integrations linked to the server are left out.
   */
  protected getServerDeviceIds(serverId: string): Set<string> {
    const ids = new Set([serverId]);
    const devices = Object.values(this.hass?.devices ?? {}).filter((device) =>
      this.isUnraidDevice(device)
    );
    let added = true;
    while (added) {
      added = false;
      for (const device of devices) {
        if (
          !ids.has(device.id) &&
          ((device.via_device_id && ids.has(device.via_device_id)) ||
            (device.parent_device_id && ids.has(device.parent_device_id)))
        ) {
          ids.add(device.id);
          added = true;
        }
      }
    }
    return ids;
  }

  /** True when a device is the given server device or one of its child devices */
  protected isServerOrChildDevice(deviceId: string, serverId: string): boolean {
    return this.getServerDeviceIds(serverId).has(deviceId);
  }

  /**
   * Find an entity by translation key or entity_id suffix.
   */
  protected getEntity(
    translationKey: string,
    domain?: string
  ): HassEntity | undefined {
    if (!this.hass?.states) return undefined;
    const device = this.getActiveDevice();
    const deviceId = device?.id;

    // Check entity registry if available: the server device first, then the
    // devices under it (e.g. the Docker device's Container Updates Available)
    if (this.hass.entities && deviceId) {
      const serverDeviceIds = this.getServerDeviceIds(deviceId);
      for (const onServer of [true, false]) {
        for (const ent of Object.values(this.hass.entities)) {
          if (
            ent.device_id &&
            (onServer
              ? ent.device_id === deviceId
              : serverDeviceIds.has(ent.device_id)) &&
            ent.translation_key === translationKey &&
            (!domain || ent.entity_id.startsWith(`${domain}.`))
          ) {
            const stateObj = this.agentStates[ent.entity_id];
            if (stateObj) return stateObj;
          }
        }
      }
    }

    // Fallback: search states by naming patterns
    const states = Object.values(this.agentStates);
    return states.find((s) => {
      if (domain && !s.entity_id.startsWith(`${domain}.`)) return false;
      if (this.hass?.entities) {
        const reg = this.hass.entities[s.entity_id];
        if (
          reg &&
          reg.platform !== "unraid_management_agent"
        )
          return false;
      }
      const objectId = s.entity_id.split(".")[1] || "";
      const keyMatch =
        objectId.endsWith(`_${translationKey}`) ||
        objectId === translationKey ||
        (translationKey === "uptime" &&
          (objectId.endsWith("_up_since") || objectId === "up_since")) ||
        (translationKey === "network_interface_ip" &&
          objectId.includes("_network_") &&
          (objectId.endsWith("_ip") || objectId.endsWith("_ip_address")));

      if (device?.name) {
        const cleanName = this.slugifyDeviceName(device.name);
        return keyMatch && objectId.includes(cleanName);
      }
      return keyMatch;
    });
  }

  /**
   * Get all network interface metrics for active server.
   */
  protected getNetworkInterfaces(): Array<{
    name: string;
    displayName: string;
    ip?: HassEntity;
    speed?: HassEntity;
    rx?: HassEntity;
    tx?: HassEntity;
    link?: HassEntity;
  }> {
    if (!this.hass?.states) return [];
    const device = this.getActiveDevice();
    const cleanName = device?.name
      ? this.slugifyDeviceName(device.name)
      : undefined;

    const ifaceMap = new Map<
      string,
      {
        name: string;
        displayName: string;
        ip?: HassEntity;
        speed?: HassEntity;
        rx?: HassEntity;
        tx?: HassEntity;
        link?: HassEntity;
      }
    >();

    for (const [entityId, stateObj] of Object.entries(this.agentStates)) {
      if (cleanName && !entityId.includes(cleanName)) continue;
      // Interface entities live on the server device itself. Entities of its
      // child devices (e.g. a "Network card (41:00)" NIC device) can also
      // contain "_network_", so skip any entity registered to another device.
      const deviceId = this.hass.entities?.[entityId]?.device_id;
      if (device?.id && deviceId && deviceId !== device.id) continue;

      if (entityId.startsWith("binary_sensor.") && entityId.includes("_network_")) {
        if (entityId.includes("_network_service_")) continue;
        const linkMatch = entityId.match(
          /_network_(?:([a-zA-Z0-9_-]+)_link|([a-zA-Z0-9_-]+))$/i
        );
        const ifaceName = linkMatch ? linkMatch[1] || linkMatch[2] : null;
        if (ifaceName) {
          if (!ifaceMap.has(ifaceName)) {
            ifaceMap.set(ifaceName, {
              name: ifaceName,
              displayName: ifaceName.toUpperCase(),
            });
          }
          ifaceMap.get(ifaceName)!.link = stateObj;
          continue;
        }
      }

      const match = entityId.match(
        /_network_([a-zA-Z0-9_-]+)_(inbound(?:_throughput)?|outbound(?:_throughput)?|rx(?:_throughput)?|tx(?:_throughput)?|speed|ip|ip_address|link)$/i
      );
      if (!match || !match[1] || !match[2]) continue;
      const ifaceName = match[1];
      const prop = match[2].toLowerCase();

      if (!ifaceMap.has(ifaceName)) {
        ifaceMap.set(ifaceName, {
          name: ifaceName,
          displayName: ifaceName.toUpperCase(),
        });
      }
      const entry = ifaceMap.get(ifaceName)!;
      if (prop.startsWith("inbound") || prop.startsWith("rx")) entry.rx = stateObj;
      else if (prop.startsWith("outbound") || prop.startsWith("tx")) entry.tx = stateObj;
      else if (prop === "speed") entry.speed = stateObj;
      else if (prop === "ip" || prop === "ip_address") entry.ip = stateObj;
      else if (prop === "link") entry.link = stateObj;
    }

    return Array.from(ifaceMap.values()).sort((a, b) =>
      a.name.localeCompare(b.name, undefined, { numeric: true })
    );
  }

  /**
   * Get boot/flash disk usage entity if present.
   */
  protected getBootDiskEntity(): HassEntity | undefined {
    if (!this.hass?.states) return undefined;
    const device = this.getActiveDevice();
    const cleanName = device?.name
      ? this.slugifyDeviceName(device.name)
      : undefined;

    return Object.values(this.agentStates).find((s) => {
      if (!s.entity_id.startsWith("sensor.")) return false;
      if (cleanName && !s.entity_id.includes(cleanName)) return false;
      return (
        (s.entity_id.includes("_disk_flash_") ||
          s.entity_id.includes("_disk_boot_") ||
          s.entity_id.endsWith("_flash_usage") ||
          s.entity_id.endsWith("_boot_usage")) &&
        s.entity_id.endsWith("_usage")
      );
    });
  }

  /**
   * Find all entities matching a translation key (e.g. disks, docker containers).
   */
  protected getEntities(
    translationKey: string,
    domain?: string
  ): HassEntity[] {
    if (!this.hass?.states) return [];
    const device = this.getActiveDevice();
    const deviceId = device?.id;

    if (this.hass.entities && deviceId) {
      // Containers and VMs may be on their own devices under the server
      const serverDeviceIds = this.getServerDeviceIds(deviceId);
      const matches: HassEntity[] = [];
      for (const ent of Object.values(this.hass.entities)) {
        const keyMatch =
          ent.translation_key === translationKey ||
          (translationKey === "docker_container" &&
            (ent.translation_key === "container" ||
              ent.translation_key === "container_device_running")) ||
          (translationKey === "docker_container_autostart" &&
            (ent.translation_key === "container_autostart" ||
              ent.translation_key === "container_device_autostart")) ||
          (translationKey === "docker_container_restart" &&
            (ent.translation_key === "container_restart" ||
              ent.translation_key === "container_device_restart")) ||
          (translationKey === "docker_container_tailscale_attention" &&
            (ent.translation_key === "container_tailscale_attention" ||
              ent.translation_key === "container_device_tailscale_attention")) ||
          (translationKey === "virtual_machine" &&
            (ent.translation_key === "vm" || ent.translation_key === "vm_power")) ||
          (translationKey === "virtual_machine_status" &&
            ent.translation_key === "vm_status") ||
          (translationKey === "vm_reboot" &&
            (ent.translation_key === "vm_restart" || ent.translation_key === "vm_reboot"));

        if (
          ent.device_id &&
          serverDeviceIds.has(ent.device_id) &&
          keyMatch &&
          (!domain || ent.entity_id.startsWith(`${domain}.`))
        ) {
          const stateObj = this.agentStates[ent.entity_id];
          if (stateObj) matches.push(stateObj);
        }
      }
      if (matches.length > 0) return matches;
    }

    // Fallback to name pattern
    const cleanName = device?.name
      ? this.slugifyDeviceName(device.name)
      : undefined;

    const matchesTranslation = (s: HassEntity) => {
      if (this.hass?.entities) {
        const reg = this.hass.entities[s.entity_id];
        if (
          reg &&
          reg.platform !== "unraid_management_agent"
        )
          return false;
      }
      if (
        translationKey === "docker_container" ||
        translationKey === "container"
      ) {
        return (
          s.entity_id.startsWith("switch.") &&
          (s.entity_id.includes("_container_") ||
            s.entity_id.includes("_docker_")) &&
          !s.entity_id.includes("_autostart")
        );
      }
      if (
        translationKey === "docker_container_autostart" ||
        translationKey === "container_autostart"
      ) {
        return (
          s.entity_id.startsWith("switch.") &&
          (s.entity_id.includes("_container_") ||
            s.entity_id.includes("_docker_")) &&
          s.entity_id.includes("_autostart")
        );
      }
      if (
        translationKey === "docker_container_restart" ||
        translationKey === "container_restart"
      ) {
        return (
          s.entity_id.startsWith("button.") &&
          (s.entity_id.includes("_container_") ||
            s.entity_id.includes("_docker_")) &&
          (s.entity_id.includes("_restart") || s.entity_id.includes("_reboot"))
        );
      }
      if (
        translationKey === "docker_container_tailscale_attention" ||
        translationKey === "container_tailscale_attention"
      ) {
        return (
          s.entity_id.startsWith("binary_sensor.") &&
          (s.entity_id.includes("_container_") ||
            s.entity_id.includes("_docker_")) &&
          s.entity_id.endsWith("_tailscale_attention")
        );
      }
      if (
        translationKey === "virtual_machine" ||
        translationKey === "vm"
      ) {
        return (
          s.entity_id.startsWith("switch.") &&
          (s.entity_id.includes("_vm_") ||
            s.entity_id.includes("_virtual_machine_"))
        );
      }
      if (
        translationKey === "virtual_machine_status" ||
        translationKey === "vm_status"
      ) {
        return (
          s.entity_id.startsWith("sensor.") &&
          (s.entity_id.includes("_vm_") ||
            s.entity_id.includes("_virtual_machine_")) &&
          s.entity_id.endsWith("_status")
        );
      }
      if (
        translationKey === "vm_reboot" ||
        translationKey === "vm_restart"
      ) {
        return (
          s.entity_id.startsWith("button.") &&
          (s.entity_id.includes("_vm_") ||
            s.entity_id.includes("_virtual_machine_")) &&
          (s.entity_id.includes("_restart") || s.entity_id.includes("_reboot"))
        );
      }
      if (translationKey === "disk_usage") {
        return (
          (s.entity_id.includes("_disk_") ||
            s.entity_id.includes("_cache") ||
            s.entity_id.includes("_parity") ||
            s.entity_id.includes("_boot") ||
            s.entity_id.includes("_flash")) &&
          s.entity_id.endsWith("_usage") &&
          !s.entity_id.includes("_array_usage") &&
          !s.entity_id.includes("_share_")
        );
      }
      if (translationKey === "disk_temperature") {
        return (
          (s.entity_id.includes("_disk_") ||
            s.entity_id.includes("_cache") ||
            s.entity_id.includes("_parity") ||
            s.entity_id.includes("_boot")) &&
          (s.entity_id.endsWith("_temperature") || s.entity_id.includes("_temp"))
        );
      }
      if (translationKey === "disk_spin") {
        return (
          (s.entity_id.includes("_disk_") ||
            s.entity_id.includes("_cache") ||
            s.entity_id.includes("_parity")) &&
          s.entity_id.includes("_spin")
        );
      }
      if (translationKey === "disk_health") {
        return (
          (s.entity_id.includes("_disk_") ||
            s.entity_id.includes("_cache") ||
            s.entity_id.includes("_parity") ||
            s.entity_id.includes("_boot")) &&
          (s.entity_id.endsWith("_health") || s.entity_id.includes("_health_"))
        );
      }
      if (translationKey === "share_usage" || translationKey === "share") {
        return (
          s.entity_id.includes("_share_") &&
          s.entity_id.endsWith("_usage")
        );
      }
      const objectId = s.entity_id.split(".")[1] || "";
      return (
        objectId === translationKey ||
        objectId.endsWith(`_${translationKey}`) ||
        objectId.includes(`_${translationKey}_`) ||
        objectId.startsWith(`${translationKey}_`)
      );
    };

    const states = Object.values(this.agentStates);
    const domainStates = domain
      ? states.filter((s) => s.entity_id.startsWith(`${domain}.`))
      : states;

    if (cleanName) {
      return domainStates.filter(
        (s) => s.entity_id.includes(cleanName) && matchesTranslation(s)
      );
    }

    return domainStates.filter((s) => matchesTranslation(s));
  }

  /**
   * Find an entity by exact or regex pattern
   */
  protected findEntity(pattern: RegExp | string): HassEntity | undefined {
    if (!this.hass?.states) return undefined;
    if (typeof pattern === "string") {
      return this.agentStates[pattern];
    }
    return Object.values(this.agentStates).find((s) =>
      pattern.test(s.entity_id)
    );
  }

  /** Toggle switch service call */
  protected async toggleEntity(entityId: string): Promise<void> {
    if (!this.hass || !this.agentStates[entityId]) return;
    const domain = entityId.split(".")[0] || "homeassistant";
    await this.hass.callService(domain, "toggle", { entity_id: entityId });
  }

  /** Press button service call */
  protected async pressButton(entityId: string): Promise<void> {
    if (!this.hass || !this.agentStates[entityId]) return;
    await this.hass.callService("button", "press", { entity_id: entityId });
  }

  /** Open more info popup */
  protected openMoreInfo(entityId: string): void {
    fireEvent(this, "hass-more-info", { entityId });
  }

  /** Navigate to a path or subview */
  protected navigate(path: string, replace = false): void {
    if (!path) return;
    if (replace) {
      window.history.replaceState(null, "", path);
    } else {
      window.history.pushState(null, "", path);
    }
    fireEvent(window, "location-changed", { replace });
  }

  protected renderHeader(
    title: string,
    subtitle: string,
    iconPath: string,
    badgeContent?: TemplateResult
  ): TemplateResult | typeof nothing {
    if (this.config.embedded || this.config.hide_header) {
      return nothing;
    }
    return html`
      <div class="header">
        <div class="header-main">
          <div class="header-icon">${iconTemplate(iconPath, 22)}</div>
          <div class="header-titles">
            <span class="header-title">${title}</span>
            <span class="header-subtitle">${subtitle}</span>
          </div>
        </div>
        ${badgeContent ? html`<div class="header-actions">${badgeContent}</div>` : ""}
      </div>
    `;
  }
}
