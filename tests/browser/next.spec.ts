import { test, expect } from "@playwright/test";
test("camadas experimentais, loja, GPS e compartilhamento", async ({
  page,
  context,
}, info) => {
  test.setTimeout(150000);
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => {
    if (
      m.type() === "warning" &&
      /Textura procedural|Kit detalhado/.test(m.text())
    )
      errors.push(m.text());
  });
  await context.grantPermissions(["geolocation"]);
  await context.setGeolocation({
    latitude: -23.52745,
    longitude: -46.80433,
    accuracy: 10,
  });
  await page.goto("/");
  const b = (name: string) => page.getByRole("button", { name, exact: true });
  await b("Alagamentos").click();
  await page.getByLabel("Simular escoamento").check();
  await page.getByLabel(/Trecho aproximado/).check();
  await expect(page.getByText(/Círculos azuis/)).toBeVisible();
  await b("Fechar histórico").click();
  await b("Passeio em terceira pessoa").click({ timeout: 30000 });
  await expect(page.locator("canvas[data-clip=Idle]")).toBeVisible({
    timeout: 50000,
  });
  await b("Mudar local").click();
  await page.getByLabel("Buscar destino").fill("Ranchão do Pescador");
  await page.locator(".tour-result").first().click();
  await b("Entrar na loja ilustrativa").click({ timeout: 10000 });
  await page.screenshot({
    path: "artifacts/inside-" + info.project.name + ".png",
  });
  await b("← Sair da loja").click();
  await b("Fechar painel").click();
  await b("Ajustes").click();
  await page.getByLabel(/Acompanhar GPS/).check();
  await expect(page.getByText(/GPS ativo/)).toBeVisible();
  await page.getByLabel(/Acompanhar GPS/).uncheck();
  await b("Copiar link da posição virtual").click();
  await expect(page.getByLabel("Link da posição")).toHaveValue(/#p=-46/);
  await b("Fechar painel").click();
  await page.screenshot({
    path: "artifacts/next-" + info.project.name + ".png",
  });
  expect(errors).toEqual([]);
});
