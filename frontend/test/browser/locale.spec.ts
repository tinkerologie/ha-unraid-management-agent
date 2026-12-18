import { expect, test, type Page } from "@playwright/test";

/** Re-render every fixture card with the given HA profile locale settings. */
async function applyLocale(page: Page, locale: Record<string, string>): Promise<void> {
  await page.evaluate(async (userLocale) => {
    const w = window as any;
    w.mockHass.states["sensor.cube_last_parity_check"].state = "2026-01-13T15:16:00Z";
    w.mockHass.states["sensor.cube_flash_free_space"] = {
      entity_id: "sensor.cube_flash_free_space",
      state: "1500.5",
      attributes: { unit_of_measurement: "MB" },
    };
    w.mockHass.entities["sensor.cube_flash_free_space"] = {
      entity_id: "sensor.cube_flash_free_space",
      device_id: "dev_1",
      platform: "unraid_management_agent",
    };
    const hass = { ...w.mockHass, locale: userLocale, config: { time_zone: "UTC" } };
    const cards = Array.from(document.getElementById("container")!.children) as any[];
    for (const card of cards) card.hass = hass;
    await Promise.all(cards.map((card) => card.updateComplete));
  }, {
    language: "en",
    number_format: "language",
    time_format: "language",
    date_format: "language",
    first_weekday: "language",
    time_zone: "server",
    ...locale,
  });
}

test.describe("hass.locale formatting in a real browser", () => {
  test.beforeEach(async ({ page }) => {
    await page.goto("/test/browser/fixture.html");
    await page.waitForFunction(() => (window as unknown as { fixtureReady?: boolean }).fixtureReady === true);
  });

  test("parity timestamps follow the 12-hour and 24-hour time_format", async ({ page }) => {
    const maintenance = page.locator("#maintenance-card");
    await applyLocale(page, { time_format: "12" });
    await expect(maintenance).toContainText(/Jan 13, 2026, 3:16\sPM/);
    await applyLocale(page, { time_format: "24" });
    await expect(maintenance).toContainText("Jan 13, 2026, 15:16");
    await expect(maintenance).not.toContainText(/[AP]M/);
  });

  test("rates and sizes follow language and number_format", async ({ page }) => {
    const network = page.locator("#network-card");
    const maintenance = page.locator("#maintenance-card");
    await applyLocale(page, { language: "de" });
    await expect(network.locator(".ltr-value", { hasText: "12,40 MB/s" })).toBeVisible();
    await expect(maintenance).toContainText("1,5 GB Free");
    await expect(maintenance).toContainText("13. Jan. 2026, 15:16");
    await applyLocale(page, { language: "de", number_format: "comma_decimal" });
    await expect(network).toContainText("12.40 MB/s");
    await applyLocale(page, { language: "en", number_format: "decimal_comma" });
    await expect(network).toContainText("12,40 MB/s");
  });

  test("RTL views keep formatted rates in LTR isolation", async ({ page }) => {
    await page.goto("/test/browser/fixture.html?dir=rtl");
    await page.waitForFunction(() => (window as unknown as { fixtureReady?: boolean }).fixtureReady === true);
    await applyLocale(page, { language: "ar", number_format: "decimal_comma" });
    const rate = page.locator("#network-card .ltr-value", { hasText: "12,40 MB/s" });
    await expect(rate).toHaveCSS("direction", "ltr");
    await expect(rate).toHaveCSS("unicode-bidi", "isolate");
  });
});
