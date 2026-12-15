import { test, expect } from "@playwright/test";
test("falha dos módulos opcionais preserva o passeio básico", async ({page})=>{
  test.setTimeout(90000)
  await page.route('**/models/{visitor,kit-small}.glb', route=>route.fulfill({status:503,body:'indisponível'}))
  const failed=page.waitForResponse(r=>r.url().endsWith('/visitor.glb')&&r.status()===503)
  await page.goto('/')
  await page.getByRole('button',{name:'Passeio em terceira pessoa'}).click()
  await failed
  await expect(page.locator('canvas[data-clip="simplified"]')).toBeVisible()
  await expect(page.locator('.tour-street')).toContainText('Antônio Zanco')
})
test("visitante alterna clipes com deslocamento e parada", async ({
  page,
}, info) => {
  test.setTimeout(120000);
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto("/");
  await page
    .getByRole("button", { name: "Passeio em terceira pessoa" })
    .click({ timeout: 40000 });
  const canvas = page.locator("canvas[data-clip]");
  const state = (name: string) =>
    expect(canvas).toHaveAttribute("data-clip", name, { timeout: 30000 });
  await state("Idle");
  await canvas.focus();
  await page.keyboard.down("w");
  await state("Walk");
  await page.keyboard.down("Shift");
  await state("Run");
  await page.screenshot({
    path: "artifacts/visitor-" + info.project.name + ".png",
  });
  await page.keyboard.up("Shift");
  await page.keyboard.up("w");
  await state("Idle");
  console.log(await canvas.evaluate((c) => ({ ...c.dataset })));
  expect(errors).toEqual([]);
});
