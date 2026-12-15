import { test, expect } from "@playwright/test";
test("território, passeio, clima e relato local", async ({
  page,
  context,
}, info) => {
  test.setTimeout(180000);
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await context.grantPermissions(["geolocation"]);
  await context.setGeolocation({ longitude: -46.80433, latitude: -23.52745 });
  await page.goto("/");
  const btn = (name: string) => page.getByRole("button", { name, exact: true });
  await btn("Alagamentos").click();
  const layer = page.waitForResponse((r) =>
    r.url().includes("territory.geojson"),
  );
  await page.getByLabel("Suscetibilidade a inundação").check();
  expect((await layer).ok()).toBeTruthy();
  await page.getByLabel("Cursos de água").check();
  await page.getByLabel("Curvas de nível").check();
  await btn("Fechar histórico").click();
  await expect(btn("Passeio em terceira pessoa")).toBeEnabled({
    timeout: 30000,
  });
  await page.screenshot({
    path: "artifacts/territorio-" + info.project.name + ".png",
  });
  await btn("Passeio em terceira pessoa").click();
  await expect(page.locator(".tour-street")).toBeVisible({ timeout: 50000 });
  await btn("Ajustes").click();
  await page.getByLabel("Ambiente", { exact: true }).selectOption("chuva");
  await page.getByText("Registrar alagamento neste ponto").click();
  await btn("Salvar relato local").click();
  await expect(page.getByText(/Relatos locais \(1\)/)).toBeVisible();
  await btn("Fechar painel").click();
  await btn("Mudar local").click();
  await page.getByLabel("Buscar destino").fill("Rua Antônio Zanco 41");
  await expect(page.locator(".tour-result").first()).toContainText("Zanco, 41");
  await page.getByLabel("Buscar destino").fill("");
  await btn("Usar GPS").click();
  await expect(page.locator(".tour-card h2")).toContainText("Zanco");
  await btn("☆ Favoritar").click();
  await expect(btn("★ Remover favorito")).toBeVisible();
  await btn("Voltar à busca").click();
  await btn("★ Favoritos").click();
  await expect(page.locator(".tour-result")).toHaveCount(1);
  await btn("Fechar painel").click();
  await page.locator(".mini-map svg").click();
  await expect(page.locator(".tour-card")).toBeVisible();
  await page.reload();
  await btn("Alagamentos").click();
  await btn("Excluir").click();
  await expect(btn("Excluir")).toHaveCount(0);
  expect(errors).toEqual([]);
});
