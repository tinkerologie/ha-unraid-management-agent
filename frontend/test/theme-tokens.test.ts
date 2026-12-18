/// <reference types="vite/client" />
import { describe, expect, it } from "vitest";
import { dashboardCardStyles } from "../src/dashboard-cards-styles";

// Card sources as written, so inline template styles are checked too.
const sources = import.meta.glob<string>("../src/*.ts", {
  query: "?raw",
  import: "default",
  eager: true,
});
const stylesheet = dashboardCardStyles.map((sheet) => sheet.cssText).join("\n");
const everything = [stylesheet, ...Object.values(sources)].join("\n");

/** Fallbacks must equal Home Assistant's defaults (frontend core/typography globals). */
const HA_DEFAULTS: Record<string, string> = {
  "--ha-space-1": "4px",
  "--ha-space-2": "8px",
  "--ha-space-3": "12px",
  "--ha-space-4": "16px",
  "--ha-space-6": "24px",
  "--ha-font-size-xs": "10px",
  "--ha-font-size-s": "12px",
  "--ha-font-size-m": "14px",
  "--ha-font-size-l": "16px",
  "--ha-font-size-xl": "20px",
  "--ha-font-weight-medium": "500",
  "--ha-font-weight-bold": "700",
  "--ha-border-radius-sm": "4px",
  "--ha-border-radius-md": "8px",
  "--ha-border-radius-lg": "12px",
  "--ha-animation-duration-fast": "150ms",
  "--ha-animation-duration-normal": "250ms",
  "--ha-card-box-shadow": "none",
  "--ha-card-backdrop-filter": "none",
  "--ha-card-border-width": "1px",
};

function rule(selector: string): string {
  const escaped = selector.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const bodies = [...stylesheet.matchAll(new RegExp(`(?:^|[},\\s])${escaped}\\s*\\{([^}]*)\\}`, "g"))].map(
    (match) => match[1]!
  );
  if (bodies.length === 0) throw new Error(`No rule for ${selector}`);
  return bodies.join("\n");
}

describe("Home Assistant theme token hygiene", () => {
  it("drops legacy --mdc-* and the non-standard --ha-card-font-family", () => {
    expect(everything).not.toMatch(/--mdc-/);
    expect(everything).not.toMatch(/--ha-card-font-family/);
    expect(rule(":host")).toContain("font-family: var(--ha-font-family-body");
  });

  it("uses fallbacks that match Home Assistant's documented defaults", () => {
    const mismatched: string[] = [];
    for (const [, name, fallback] of everything.matchAll(/var\((--ha-[a-z0-9-]+),\s*([^,()]+?)\)/g)) {
      const expected = HA_DEFAULTS[name!];
      if (expected !== undefined && fallback!.trim() !== expected) {
        mismatched.push(`${name}, ${fallback!.trim()}`);
      }
    }
    expect(mismatched).toEqual([]);
  });

  it("uses Home Assistant motion tokens instead of hardcoded durations", () => {
    const transitions = [...everything.matchAll(/transition:\s*([^;"]+)/g)].map((m) => m[1]!);
    expect(transitions.length).toBeGreaterThan(0);
    for (const value of transitions) {
      if (value.trim() === "none !important") continue;
      expect(value).toMatch(/var\(--ha-animation-duration-(fast|normal)/);
      expect(value).not.toMatch(/\b\d*\.?\d+m?s\b(?![^(]*\))/);
    }
    // Reduced motion still disables every transition and animation.
    expect(stylesheet).toMatch(
      /@media \(prefers-reduced-motion: reduce\)\s*\{[^}]*\{[^}]*transition: none !important;[^}]*animation: none !important;/
    );
  });

  it("styles ha-card and headers with Home Assistant card variables", () => {
    const card = rule("ha-card");
    expect(card).toContain("box-shadow: var(--ha-card-box-shadow, none)");
    expect(card).toContain("backdrop-filter: var(--ha-card-backdrop-filter, none)");
    const title = rule(".header-title");
    expect(title).toContain("color: var(--ha-card-header-color, var(--unraid-text))");
    expect(title).toContain("font-family: var(--ha-card-header-font-family, inherit)");
    // Compact header density: keep 16px, not the 24px --ha-card-header-font-size.
    expect(title).toContain("font-size: var(--ha-font-size-l, 16px)");
    expect(title).not.toMatch(/font-size:\s*var\(--ha-card-header-font-size/);
  });

  it("dims the native dialog backdrop with --ha-dialog-scrim-backdrop-filter", () => {
    const backdrop = rule("dialog::backdrop");
    expect(backdrop).toContain("backdrop-filter: var(--ha-dialog-scrim-backdrop-filter, brightness(68%))");
  });

  it("layers semantic --ha-color-* fallbacks under the classic variables", () => {
    const host = stylesheet;
    for (const [classic, semantic] of [
      ["--primary-color", "--ha-color-fill-primary-loud-resting"],
      ["--success-color", "--ha-color-fill-success-loud-resting"],
      ["--warning-color", "--ha-color-fill-warning-loud-resting"],
      ["--error-color", "--ha-color-fill-danger-loud-resting"],
      ["--disabled-text-color", "--ha-color-text-disabled"],
      ["--card-background-color", "--ha-color-surface-default"],
      ["--divider-color", "--ha-color-border-neutral-quiet"],
      ["--primary-text-color", "--ha-color-text-primary"],
      ["--secondary-text-color", "--ha-color-text-secondary"],
      ["--text-primary-color", "--ha-color-on-primary-loud"],
    ]) {
      expect(host).toMatch(new RegExp(`var\\(\\s*${classic},\\s*var\\(${semantic},`));
    }
    expect(host).toMatch(/var\(--info-color,/);
  });

  it("has no raw-pixel paddings in card template inline styles", () => {
    const offenders: string[] = [];
    for (const [file, source] of Object.entries(sources)) {
      for (const [attr] of source.matchAll(/style="[^"]*"/g)) {
        if (/padding[a-z-]*:\s*\d+px/.test(attr)) offenders.push(`${file}: ${attr}`);
      }
    }
    expect(offenders).toEqual([]);
  });
});
