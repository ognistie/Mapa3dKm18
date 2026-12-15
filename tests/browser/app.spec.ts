import { test, expect } from '@playwright/test';
test('catálogo, seleção por teclado e filtros', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('button', { name: 'Alagamentos' }).click();
  const card = page.getByRole('button', { name: /HISTÓRICO · 2011/ });
  await expect(card).toBeVisible();
  await card.focus();
  await page.keyboard.press('Enter');
  const detail = page.getByRole('region', { name: 'Detalhes da evidência' });
  await expect(detail).toBeFocused();
  await expect(detail).toContainText('Desconhecida');
  await page.getByRole('button', { name: 'Fechar detalhes' }).click();
  await expect(card).toBeFocused();
  await page.getByLabel('Fenômeno').selectOption('enxurrada');
  await expect(
    page.getByText('Nenhum registro corresponde aos filtros.', {
      exact: false,
    }),
  ).toBeVisible();
  await expect(card).toHaveCount(0);
  await page.getByLabel('Fenômeno').selectOption('todos');
  await page.getByRole('checkbox', { name: 'Registros históricos' }).uncheck();
  await expect(card).toHaveCount(0);
});
test('maquete local sem chamadas Google ou tiles externos', async ({
  page,
}) => {
  const googleRequests: string[] = [];
  page.on('request', (req) => {
    if (
      req.url().includes('maps.googleapis.com') ||
      req.url().includes('tile.openstreetmap.org')
    )
      googleRequests.push(req.url());
  });
  await page.goto('/');
  await expect(
    page.getByRole('button', { name: 'Passeio em terceira pessoa' }),
  ).toBeVisible();
  expect(googleRequests).toEqual([]);
});
test('erro no catálogo é explícito e permite recuperação', async ({ page }) => {
  await page.route('**/data/records.geojson', (route) =>
    route.fulfill({ status: 503, body: 'indisponível' }),
  );
  await page.goto('/');
  await expect(page.getByRole('alert')).toContainText('HTTP 503');
  await expect(
    page.getByText('A quantidade de ocorrências é desconhecida.', {
      exact: false,
    }),
  ).toBeVisible();
  await page.unroute('**/data/records.geojson');
  await page.getByRole('button', { name: 'Recarregar catálogo' }).click();
  await page.getByRole('button', { name: 'Alagamentos' }).click();
  await expect(
    page.getByRole('button', { name: /HISTÓRICO · 2011/ }),
  ).toBeVisible();
});
test('modelo indisponível não impede consultar evidências', async ({
  page,
}) => {
  await page.route('**/data/scene-buildings.geojson', (route) =>
    route.fulfill({ status: 503, body: 'indisponível' }),
  );
  await page.goto('/');
  await expect(
    page.getByText('Dados 3D indisponíveis', { exact: false }),
  ).toBeVisible();
  await page.getByRole('button', { name: 'Alagamentos' }).click();
  await page.getByRole('button', { name: /HISTÓRICO · 2011/ }).click();
  await expect(
    page.getByRole('region', { name: 'Detalhes da evidência' }),
  ).toContainText('Av. Comandante Sampaio');
});
test('escolher rua inicia o personagem e permite mudar sem voltar ao mapa', async ({
  page,
}) => {
  test.setTimeout(100000);
  await page.goto('/');
  await page
    .getByLabel('Escolher rua do KM 18')
    .selectOption('Rua Milton Pioli');
  const street = page.locator('.tour-street');
  await expect(street).toContainText('Milton Pioli', { timeout: 35000 });
  await page.getByRole('button', { name: 'Mudar local' }).click();
  await page.getByLabel('Buscar destino').fill('Rua Antônio Zanco');
  await page.locator('.tour-result').first().click();
  await page.getByRole('button', { name: 'Ir para este local' }).click();
  await expect(street).toContainText('Zanco', { timeout: 12000 });
  await page.keyboard.press('Escape');
  await expect(
    page.getByRole('button', { name: 'Retomar passeio' }),
  ).toBeVisible();
});
test('falha no piso dá saída para o mapa', async ({ page }) => {
  await page.route('**/data/walk.json', (r) => r.fulfill({ status: 503 }));
  await page.goto('/');
  await page
    .getByRole('button', { name: 'Passeio em terceira pessoa' })
    .click();
  await expect(page.locator('.tour-card')).toContainText('Piso indisponível');
  await page.getByRole('button', { name: '← Mapa' }).click();
  await expect(page.getByLabel('Escolher rua do KM 18')).toBeVisible();
});
test('arrastar a câmera mantém a posição', async ({ page }) => {
  test.setTimeout(90000);
  await page.goto('/');
  await page
    .getByRole('button', { name: 'Passeio em terceira pessoa' })
    .click();
  await expect(page.locator('.tour-street')).toBeVisible({ timeout: 35000 });
  const read = async () => {
    await page.getByRole('button', { name: 'Ajustes' }).click();
    const value = await page.locator('.tour output').innerText();
    await page.getByLabel('Fechar painel').click();
    return value;
  };
  const before = await read();
  await page.mouse.move(160, 330);
  await page.mouse.down();
  await page.mouse.move(280, 320, { steps: 3 });
  await page.mouse.up();
  expect(await read()).toBe(before);
});
test('layout sem transbordamento e captura da visualização real', async ({
  page,
}, info) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/');
  await expect(page.locator('canvas.maplibregl-canvas')).toBeVisible();
  const bounds = await page.locator('canvas.maplibregl-canvas').boundingBox();
  expect(bounds?.height).toBeGreaterThanOrEqual(400);
  await expect(page.locator('.map-status')).toHaveCount(0, { timeout: 25000 });
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth,
    ),
  ).toBe(true);
  if (info.project.name === 'desktop')
    expect(
      await page.evaluate(
        () => document.documentElement.scrollHeight <= window.innerHeight + 1,
      ),
    ).toBe(true);
  await page.screenshot({
    path: `artifacts/${info.project.name}.png`,
    fullPage: true,
  });
  expect(errors).toEqual([]);
});
