import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import "../src/index";
import { UnraidDockerCard } from "../src/docker-card";
import { UnraidVmCard } from "../src/vm-card";
import {
  FailedIconUrls,
  RESOURCE_ICON_RETRY_MS,
  failedResourceIcons,
  safeResourceIconUrl,
} from "../src/resource-icon";
import { dashboardCardStyles } from "../src/dashboard-cards-styles";
import type { HassEntity, HomeAssistant } from "../src/ha-types";

const PROXY = "/api/unraid_management_agent/icon/entry123/docker/plex?token=abc_-123&v=deadbeef";
const VM_PROXY = "/api/unraid_management_agent/icon/entry123/vm/Home%20Assistant?token=abc";
const EXTERNAL = "https://raw.githubusercontent.com/example/icons/plex.png";

function state(entity_id: string, value: string, attributes: Record<string, unknown>): HassEntity {
  return { entity_id, state: value, attributes, last_changed: "", last_updated: "" };
}

function mockHass(pictures: { docker?: unknown; vm?: unknown } = {}): HomeAssistant {
  const states: Record<string, HassEntity> = {
    "switch.cube_docker_container_plex": state("switch.cube_docker_container_plex", "on", {
      friendly_name: "plex",
      ...(pictures.docker === undefined ? {} : { entity_picture: pictures.docker }),
    }),
    "switch.cube_docker_container_sonarr": state("switch.cube_docker_container_sonarr", "off", {
      friendly_name: "sonarr",
    }),
    "switch.cube_virtual_machine_ha": state("switch.cube_virtual_machine_ha", "on", {
      friendly_name: "Home Assistant",
      ...(pictures.vm === undefined ? {} : { entity_picture: pictures.vm }),
    }),
  };
  const entities: NonNullable<HomeAssistant["entities"]> = {};
  for (const entity_id of Object.keys(states)) {
    entities[entity_id] = { entity_id, device_id: "dev_1", platform: "unraid_management_agent" };
  }
  return {
    states,
    entities,
    devices: {
      dev_1: { id: "dev_1", name: "Cube", identifiers: [["unraid_management_agent", "uuid-1234"]] },
    },
    callService: vi.fn(async () => undefined),
  };
}

async function mount<T extends UnraidDockerCard | UnraidVmCard>(card: T, hass: HomeAssistant, config: Record<string, unknown> = {}): Promise<T> {
  card.setConfig({ type: "test", ...config });
  card.hass = hass;
  document.body.appendChild(card);
  await card.updateComplete;
  return card;
}

function icons(card: Element): HTMLImageElement[] {
  return Array.from(card.shadowRoot!.querySelectorAll<HTMLImageElement>("img.resource-icon"));
}

beforeEach(() => failedResourceIcons.clear());
afterEach(() => {
  vi.useRealTimers();
  document.body.innerHTML = "";
});

describe("safeResourceIconUrl", () => {
  it.each([
    PROXY,
    VM_PROXY,
    "/api/unraid_management_agent/icon/entry123/docker/plex",
    EXTERNAL,
    "http://192.168.1.10/state/plugins/dynamix.docker.manager/images/plex-icon.png",
    "HTTPS://example.com/a.png",
  ])("accepts %s", (url) => {
    expect(safeResourceIconUrl(url)).toBe(url);
  });

  it.each([
    undefined,
    null,
    42,
    {},
    "",
    "javascript:alert(1)",
    "JavaScript:alert(1)",
    "data:image/png;base64,iVBORw0KGgo=",
    "//evil.example/icon.png",
    "/\\evil.example/icon.png",
    "ftp://example.com/icon.png",
    "blob:https://example.com/1",
    "icon.png",
    "/local/icon.png",
    "/api/other/icon/entry/docker/plex",
    "/api/unraid_management_agent/icon/entry/docker",
    "/api/unraid_management_agent/icon/entry/docker/plex/extra",
    "/api/unraid_management_agent/icon/entry/docker/../../../config",
    "/api/unraid_management_agent/icon/entry/docker/%2e%2E",
    "/api/unraid_management_agent/icon/entry//plex",
    "/api/unraid_management_agent/icon/entry/docker/plex#x",
    "/api/unraid_management_agent/icon/entry/docker/pl ex",
    "https://user:pass@example.com/a.png",
    "https://example.com/a\n.png",
    "https://example.com/a\\b.png",
    "https://",
    `https://example.com/${"a".repeat(2048)}`,
  ])("rejects %s", (url) => {
    expect(safeResourceIconUrl(url)).toBeUndefined();
  });
});

describe("FailedIconUrls", () => {
  it("blocks a failed URL for the retry backoff, then allows a retry", () => {
    let now = 1_000;
    const cache = new FailedIconUrls(10, RESOURCE_ICON_RETRY_MS, () => now);
    expect(RESOURCE_ICON_RETRY_MS).toBe(5 * 60 * 1000);
    cache.markFailed("a");
    expect(cache.isBlocked("a")).toBe(true);
    expect(cache.isBlocked("b")).toBe(false);
    now += RESOURCE_ICON_RETRY_MS - 1;
    expect(cache.isBlocked("a")).toBe(true);
    now += 1;
    expect(cache.isBlocked("a")).toBe(false);
    expect(cache.size).toBe(0);
  });

  it("stays bounded by evicting the oldest failures", () => {
    const cache = new FailedIconUrls(3, RESOURCE_ICON_RETRY_MS, () => 0);
    for (const url of ["a", "b", "c", "d"]) cache.markFailed(url);
    expect(cache.size).toBe(3);
    expect(cache.isBlocked("a")).toBe(false);
    expect(cache.isBlocked("d")).toBe(true);
    // A repeat failure refreshes its position.
    cache.markFailed("b");
    cache.markFailed("e");
    expect(cache.isBlocked("b")).toBe(true);
    expect(cache.isBlocked("c")).toBe(false);
  });
});

describe("resource icons in the Docker card", () => {
  it("renders a 24px icon beside the status dot in grid tiles", async () => {
    const card = await mount(new UnraidDockerCard(), mockHass({ docker: PROXY }));
    const img = icons(card)[0]!;
    expect(icons(card)).toHaveLength(1);
    expect(img.getAttribute("src")).toBe(PROXY);
    expect(img.getAttribute("alt")).toBe("");
    expect(img.getAttribute("loading")).toBe("lazy");
    expect(img.getAttribute("width")).toBe("24");
    expect(img.getAttribute("height")).toBe("24");
    expect(img.classList.contains("resource-icon-grid")).toBe(true);
    // Same-origin proxy URLs keep the default referrer policy.
    expect(img.hasAttribute("referrerpolicy")).toBe(false);
    const tile = img.closest(".container-tile")!;
    expect(tile.querySelector(".status-dot")).not.toBeNull();
    expect(img.previousElementSibling?.classList.contains("status-dot")).toBe(true);
  });

  it("renders a 28px icon in list rows, with no-referrer for external URLs", async () => {
    const card = await mount(new UnraidDockerCard(), mockHass({ docker: EXTERNAL }), { view_mode: "list" });
    const img = icons(card)[0]!;
    expect(img.getAttribute("src")).toBe(EXTERNAL);
    expect(img.getAttribute("width")).toBe("28");
    expect(img.classList.contains("resource-icon-row")).toBe(true);
    expect(img.getAttribute("referrerpolicy")).toBe("no-referrer");
    expect(img.closest(".list-row")?.querySelector(".status-dot")).not.toBeNull();
  });

  it("renders no image for unsafe or missing pictures and keeps status dots", async () => {
    const card = await mount(new UnraidDockerCard(), mockHass({ docker: "javascript:alert(1)" }));
    expect(icons(card)).toHaveLength(0);
    expect(card.shadowRoot!.querySelectorAll(".status-dot")).toHaveLength(2);
    expect(card.shadowRoot!.innerHTML).not.toContain("javascript:");
  });

  it("falls back to the status dot on error without re-render loops", async () => {
    const card = await mount(new UnraidDockerCard(), mockHass({ docker: PROXY }));
    const update = vi.spyOn(card, "requestUpdate");
    const img = icons(card)[0]!;
    img.dispatchEvent(new Event("error"));
    await card.updateComplete;
    expect(icons(card)).toHaveLength(0);
    expect(failedResourceIcons.isBlocked(PROXY)).toBe(true);
    expect(card.shadowRoot!.querySelectorAll(".status-dot")).toHaveLength(2);

    // A late duplicate error from the detached image does nothing.
    img.dispatchEvent(new Event("error"));
    // New states keep the icon hidden during the backoff.
    card.hass = mockHass({ docker: PROXY });
    await card.updateComplete;
    expect(icons(card)).toHaveLength(0);
    expect(update.mock.calls.filter((call) => call.length === 0)).toHaveLength(1);
  });

  it("retries a failed icon after the 5-minute backoff", async () => {
    vi.useFakeTimers({ toFake: ["Date"] });
    vi.setSystemTime(new Date("2026-12-18T10:00:00Z"));
    const card = await mount(new UnraidDockerCard(), mockHass({ docker: PROXY }));
    icons(card)[0]!.dispatchEvent(new Event("error"));
    await card.updateComplete;
    expect(icons(card)).toHaveLength(0);

    vi.setSystemTime(new Date("2026-12-18T10:04:59Z"));
    card.hass = mockHass({ docker: PROXY });
    await card.updateComplete;
    expect(icons(card)).toHaveLength(0);

    vi.setSystemTime(new Date("2026-12-18T10:05:01Z"));
    card.hass = mockHass({ docker: PROXY });
    await card.updateComplete;
    expect(icons(card)).toHaveLength(1);
  });

  it("shows a changed icon URL right away even while the old one is backed off", async () => {
    const card = await mount(new UnraidDockerCard(), mockHass({ docker: PROXY }));
    icons(card)[0]!.dispatchEvent(new Event("error"));
    await card.updateComplete;
    const next = PROXY.replace("v=deadbeef", "v=cafe");
    card.hass = mockHass({ docker: next });
    await card.updateComplete;
    expect(icons(card).map((img) => img.getAttribute("src"))).toEqual([next]);
  });
});

describe("resource icons in the VM card", () => {
  it("renders a 28px icon beside the status dot", async () => {
    const card = await mount(new UnraidVmCard(), mockHass({ vm: VM_PROXY }));
    const img = icons(card)[0]!;
    expect(img.getAttribute("src")).toBe(VM_PROXY);
    expect(img.getAttribute("alt")).toBe("");
    expect(img.getAttribute("width")).toBe("28");
    expect(img.classList.contains("resource-icon-row")).toBe(true);
    expect(img.previousElementSibling?.classList.contains("status-dot")).toBe(true);
  });

  it("falls back to the status dot when the image fails or the URL is unsafe", async () => {
    const card = await mount(new UnraidVmCard(), mockHass({ vm: VM_PROXY }));
    icons(card)[0]!.dispatchEvent(new Event("error"));
    await card.updateComplete;
    expect(icons(card)).toHaveLength(0);
    expect(card.shadowRoot!.querySelector(".status-dot")).not.toBeNull();

    card.hass = mockHass({ vm: "//evil.example/x.png" });
    await card.updateComplete;
    expect(icons(card)).toHaveLength(0);
  });
});

describe("resource icon styles", () => {
  it("uses compact rounded, contained icons", () => {
    const css = dashboardCardStyles.map((sheet) => sheet.cssText).join("\n");
    expect(css).toMatch(/\.resource-icon\s*\{[^}]*object-fit:\s*contain/);
    expect(css).toMatch(/\.resource-icon\s*\{[^}]*border-radius:\s*var\(--ha-border-radius-sm, 4px\)/);
    expect(css).toMatch(/\.resource-icon\s*\{[^}]*flex-shrink:\s*0/);
    expect(css).toMatch(/\.resource-icon-grid\s*\{[^}]*inline-size:\s*24px/);
    expect(css).toMatch(/\.resource-icon-row\s*\{[^}]*inline-size:\s*28px/);
  });
});
