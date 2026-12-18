import { expect, test, type Page } from "@playwright/test";

test.beforeEach(async ({ page }) => {
  await page.goto("/test/browser/fixture.html");
  await page.waitForFunction(
    () => (window as unknown as { fixtureReady?: boolean }).fixtureReady === true
  );
});

/** Apply theme variables the way HA does: inline on the document element. */
async function applyTheme(page: Page, vars: Record<string, string>): Promise<void> {
  await page.evaluate((entries) => {
    const root = document.documentElement.style;
    for (const [name, value] of Object.entries(entries)) root.setProperty(name, value);
  }, vars);
}

async function computed(
  page: Page,
  card: string,
  selector: string,
  props: string[],
  pseudo?: string
): Promise<string[]> {
  return page.evaluate(
    ({ card, selector, props, pseudo }) => {
      const el = document.getElementById(card)!.shadowRoot!.querySelector(selector)!;
      const style = getComputedStyle(el, pseudo);
      return props.map((p) => style.getPropertyValue(p).trim());
    },
    { card, selector, props, pseudo }
  );
}

const THEMES = [
  {
    theme: "light",
    vars: {
      "--ha-card-box-shadow": "rgb(0, 0, 0) 0px 2px 4px 0px",
      "--ha-card-backdrop-filter": "blur(6px)",
      "--ha-card-header-color": "rgb(10, 20, 30)",
      "--ha-card-header-font-family": "Georgia",
      "--ha-font-family-body": "Verdana",
      "--ha-color-fill-success-loud-resting": "rgb(0, 120, 0)",
      "--ha-color-fill-danger-loud-resting": "rgb(180, 0, 0)",
      "--ha-dialog-scrim-backdrop-filter": "blur(3px)",
    },
    scrim: "blur(3px)",
  },
  {
    theme: "dark",
    vars: {
      "--ha-card-box-shadow": "rgb(255, 255, 255) 0px 0px 8px 0px",
      "--ha-card-backdrop-filter": "saturate(1.5)",
      "--ha-card-header-color": "rgb(240, 230, 220)",
      "--ha-card-header-font-family": "Courier",
      "--ha-font-family-body": "Tahoma",
      "--ha-color-fill-success-loud-resting": "rgb(80, 200, 80)",
      "--ha-color-fill-danger-loud-resting": "rgb(250, 90, 90)",
      "--ha-dialog-scrim-backdrop-filter": "brightness(40%)",
    },
    // Chromium serialises the computed percentage as a number.
    scrim: "brightness(0.4)",
  },
];

for (const { theme, vars, scrim } of THEMES) {
  test(`custom ${theme} theme variables reach the cards`, async ({ page }) => {
    await applyTheme(page, vars);

    expect(await computed(page, "server-card", "ha-card", ["box-shadow", "backdrop-filter"])).toEqual([
      vars["--ha-card-box-shadow"],
      vars["--ha-card-backdrop-filter"],
    ]);
    const [color, family] = await computed(page, "server-card", ".header-title", ["color", "font-family"]);
    expect(color).toBe(vars["--ha-card-header-color"]);
    expect(family).toBe(vars["--ha-card-header-font-family"]);
    expect(await computed(page, "server-card", "ha-card", ["font-family"])).toEqual([
      vars["--ha-font-family-body"],
    ]);

    // Semantic tokens colour status indicators when classic variables are unset.
    expect(await computed(page, "docker-card", ".status-dot.online", ["background-color"])).toEqual([
      vars["--ha-color-fill-success-loud-resting"],
    ]);
  });

  test(`${theme} theme scrim filter reaches the confirmation dialog backdrop`, async ({ page }) => {
    await applyTheme(page, vars);
    const card = page.locator("#docker-card");
    await card.getByRole("button", { name: /Restart .*plex/ }).click();
    await expect(card.getByRole("dialog")).toBeVisible();
    expect(await computed(page, "docker-card", "dialog", ["backdrop-filter"], "::backdrop")).toEqual([
      scrim,
    ]);
    // The destructive action is coloured by the semantic danger token.
    expect(await computed(page, "docker-card", "dialog .btn-danger", ["color"])).toEqual([
      vars["--ha-color-fill-danger-loud-resting"],
    ]);
  });
}

test("embedded cards drop the surface shadow and filter", async ({ page }) => {
  await page.goto("/test/browser/fixture.html?embedded");
  await page.waitForFunction(
    () => (window as unknown as { fixtureReady?: boolean }).fixtureReady === true
  );
  await applyTheme(page, THEMES[0]!.vars);
  expect(await computed(page, "server-card", "ha-card", ["box-shadow", "backdrop-filter"])).toEqual([
    "none",
    "none",
  ]);
});

test("cards default to no shadow, no filter and a dimmed dialog backdrop", async ({ page }) => {
  expect(await computed(page, "server-card", "ha-card", ["box-shadow", "backdrop-filter"])).toEqual([
    "none",
    "none",
  ]);
  const card = page.locator("#docker-card");
  await card.getByRole("button", { name: /Restart .*plex/ }).click();
  await expect(card.getByRole("dialog")).toBeVisible();
  expect(await computed(page, "docker-card", "dialog", ["backdrop-filter"], "::backdrop")).toEqual([
    "brightness(0.68)",
  ]);
});

test("classic theme variables keep precedence over semantic tokens", async ({ page }) => {
  await applyTheme(page, {
    "--success-color": "rgb(1, 2, 3)",
    "--ha-color-fill-success-loud-resting": "rgb(200, 200, 200)",
    "--primary-text-color": "rgb(4, 5, 6)",
    "--ha-color-text-primary": "rgb(210, 210, 210)",
  });
  expect(await computed(page, "docker-card", ".status-dot.online", ["background-color"])).toEqual([
    "rgb(1, 2, 3)",
  ]);
  // Header colour follows the classic text colour when the theme sets no header colour.
  expect(await computed(page, "server-card", ".header-title", ["color"])).toEqual(["rgb(4, 5, 6)"]);
});

test("transitions follow Home Assistant motion tokens", async ({ page }) => {
  const defaults = await computed(page, "docker-card", ".btn", ["transition-duration"]);
  expect(defaults).toEqual(["0.15s"]);
  await applyTheme(page, {
    "--ha-animation-duration-fast": "400ms",
    "--ha-animation-duration-normal": "600ms",
  });
  expect(await computed(page, "docker-card", ".btn", ["transition-duration"])).toEqual(["0.4s"]);
  expect(await computed(page, "storage-card", ".progress-fill", ["transition-duration"])).toEqual(["0.6s"]);
});

test("compact controls keep their original pixel sizes", async ({ page }) => {
  // #337 swapped raw pixels for tokens without altering card layouts
  const box = (card: string, selector: string) =>
    page.evaluate(
      ({ card, selector }) => {
        const el = document.getElementById(card)!.shadowRoot!.querySelector(selector)!;
        const { width, height } = el.getBoundingClientRect();
        return { width, height };
      },
      { card, selector }
    );
  const sides = ["padding-top", "padding-right", "padding-bottom", "padding-left"];

  expect(await computed(page, "docker-card", ".btn-icon.btn-compact", sides)).toEqual(["2px", "2px", "2px", "2px"]);
  // The tap-target minimum, not the padding, sets the outer size
  expect(await box("docker-card", ".btn-icon.btn-compact")).toEqual({ width: 48, height: 48 });
  expect(await computed(page, "vm-card", ".btn.btn-compact", sides)).toEqual(["3px", "8px", "3px", "8px"]);
  expect(await computed(page, "shares-card", ".badge.badge-compact", sides)).toEqual(["1px", "8px", "1px", "8px"]);
  const badge = await page.evaluate(() => {
    for (const card of document.querySelectorAll("#container > *")) {
      const el = card.shadowRoot?.querySelector(".badge:not(.badge-compact)");
      if (el) return getComputedStyle(el).padding;
    }
    return undefined;
  });
  expect(badge).toBe("3px 8px");

  // Still token-backed: a theme's spacing scale moves them
  await applyTheme(page, { "--ha-space-1": "8px" });
  expect(await computed(page, "docker-card", ".btn-icon.btn-compact", ["padding-top"])).toEqual(["4px"]);
  // .btn transitions all properties, so wait for the padding to settle
  await expect.poll(() => computed(page, "vm-card", ".btn.btn-compact", ["padding-top"])).toEqual(["6px"]);
});
