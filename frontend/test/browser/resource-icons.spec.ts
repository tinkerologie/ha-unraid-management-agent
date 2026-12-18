import { expect, test, type Page } from "@playwright/test";

test.beforeEach(async ({ page }) => {
  await page.goto("/test/browser/fixture.html");
  await page.waitForFunction(
    () => (window as unknown as { fixtureReady?: boolean }).fixtureReady === true
  );
});

/** Rendered size and load state of each resource icon in a card. */
async function iconBoxes(page: Page, id: string): Promise<{ w: number; h: number; loaded: boolean; fit: string }[]> {
  const card = page.locator(`#${id}`);
  await expect(card.locator("img.resource-icon").first()).toBeVisible();
  return card.locator("img.resource-icon").evaluateAll((imgs) =>
    (imgs as HTMLImageElement[]).map((img) => {
      const r = img.getBoundingClientRect();
      return { w: r.width, h: r.height, loaded: img.complete && img.naturalWidth > 0, fit: getComputedStyle(img).objectFit };
    })
  );
}

async function setPicture(page: Page, id: string, entityId: string, picture: string): Promise<void> {
  await page.evaluate(
    ([cardId, entity, url]) => {
      const el = document.getElementById(cardId!) as HTMLElement & {
        hass: { states: Record<string, { attributes: Record<string, unknown> }> };
        updateComplete: Promise<boolean>;
      };
      const states = { ...el.hass.states };
      states[entity!] = { ...states[entity!]!, attributes: { ...states[entity!]!.attributes, entity_picture: url } };
      el.hass = { ...el.hass, states };
      return el.updateComplete;
    },
    [id, entityId, picture]
  );
}

test("Docker grid tiles show 24px resource icons beside the status dot", async ({ page }) => {
  await expect.poll(async () => (await iconBoxes(page, "docker-card"))[0]?.loaded).toBe(true);
  expect(await iconBoxes(page, "docker-card")).toEqual([{ w: 24, h: 24, loaded: true, fit: "contain" }]);
  await expect(page.locator("#docker-card .container-tile .status-dot")).toHaveCount(1);
});

test("Docker list rows and VM rows show 28px resource icons", async ({ page }) => {
  const docker = page.locator("#docker-card");
  await docker.getByRole("button", { name: "Switch to list view" }).click();
  await expect(docker.locator(".list-row img.resource-icon")).toHaveCount(1);
  expect((await iconBoxes(page, "docker-card")).map(({ w, h }) => [w, h])).toEqual([[28, 28]]);
  await expect.poll(async () => (await iconBoxes(page, "vm-card"))[0]?.loaded).toBe(true);
  expect(await iconBoxes(page, "vm-card")).toEqual([{ w: 28, h: 28, loaded: true, fit: "contain" }]);
  await expect(page.locator("#vm-card .list-row .status-dot")).toHaveCount(1);
});

test("broken icons fall back to the status dot without retrying", async ({ page }) => {
  const requests: string[] = [];
  page.on("request", (request) => {
    if (request.url().includes("/broken")) requests.push(request.url());
  });
  const broken = "/api/unraid_management_agent/icon/entry1/docker/broken?token=fixture";
  await setPicture(page, "docker-card", "switch.cube_docker_container_plex", broken);
  await expect(page.locator("#docker-card img.resource-icon")).toHaveCount(0);
  await expect(page.locator("#docker-card .status-dot")).toHaveCount(1);

  // Further state updates keep the fallback during the backoff.
  await setPicture(page, "docker-card", "switch.cube_docker_container_plex", broken);
  await page.waitForTimeout(200);
  await expect(page.locator("#docker-card img.resource-icon")).toHaveCount(0);
  expect(requests).toHaveLength(1);
});

test("unsafe pictures are never rendered", async ({ page }) => {
  for (const url of ["javascript:alert(1)", "data:image/png;base64,AAAA", "//evil.example/x.png"]) {
    await setPicture(page, "vm-card", "switch.cube_virtual_machine_ha", url);
    await expect(page.locator("#vm-card img")).toHaveCount(0);
  }
});

for (const dir of ["ltr", "rtl"]) {
  test(`Docker list view with icons fits a 300px ${dir} column`, async ({ page }) => {
    await page.goto(`/test/browser/fixture.html?width=300&dir=${dir}&longNames=1`);
    await page.waitForFunction(() => (window as unknown as { fixtureReady?: boolean }).fixtureReady);
    const docker = page.locator("#docker-card");
    await docker.getByRole("button", { name: "Switch to list view" }).click();
    await expect(docker.locator(".list-row img.resource-icon")).toHaveCount(1);
    const spilled = await page.evaluate(() => {
      const found: string[] = [];
      for (const id of ["docker-card", "vm-card"]) {
        const host = document.getElementById(id)!;
        const box = host.getBoundingClientRect();
        for (const el of host.shadowRoot!.querySelectorAll<HTMLElement>("*")) {
          const r = el.getBoundingClientRect();
          if (r.width > 0 && (r.right > box.right + 1 || r.left < box.left - 1)) found.push(`${id}: ${el.className}`);
        }
        if (host.scrollWidth > host.clientWidth) found.push(`${id}: host`);
      }
      return found;
    });
    expect(spilled).toEqual([]);
  });
}
