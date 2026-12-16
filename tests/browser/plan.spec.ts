import { expect, test } from "@playwright/test";

test("planta sob demanda e passeio com as novas pegadas", async ({ page }) => {
  test.setTimeout(120000);
  const errors: string[] = [];
  page.on("pageerror", e => errors.push(e.message));
  let requests = 0;
  page.on("request", r => {
    if (r.url().endsWith("/plan-lines.geojson")) requests++;
  });
  const buildings = page.waitForResponse("**/data/plan.geojson");
  await page.goto("/");
  expect((await buildings).ok()).toBe(true);
  await page.getByRole("button", {name:"Alagamentos", exact:true}).click();
  const toggle = page.getByLabel("Comparar com a planta do KM 18");
  expect(requests).toBe(0);
  const lines = page.waitForResponse("**/data/plan-lines.geojson");
  await toggle.check();
  expect((await lines).ok()).toBe(true);
  await toggle.uncheck();
  await toggle.check();
  await page.getByRole("button", {name:"Fechar histórico"}).click();
  await page.getByRole("button", {name:"Passeio em terceira pessoa"}).click();
  await expect(page.locator("canvas[data-clip=Idle]")).toBeVisible({timeout:60000});
  expect(requests).toBe(1);
  expect(errors).toEqual([]);
});
