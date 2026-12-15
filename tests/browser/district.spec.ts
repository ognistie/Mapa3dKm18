import { test, expect } from '@playwright/test';
test('vitrine local, navegação por toque e consulta de comércio', async ({
  page,
}, info) => {
  test.setTimeout(150000);
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('/');
  const button = (name: string) =>
    page.getByRole('button', { name, exact: true });
  await expect(button('Passeio em terceira pessoa')).toBeVisible({
    timeout: 30000,
  });
  await page.screenshot({
    path: 'artifacts/atlas-' + info.project.name + '.png',
  });
  await button('Passeio em terceira pessoa').click();
  await expect(page.locator('.tour-street')).toBeVisible({ timeout: 40000 });
  await expect(page.getByText('Mobiliário 3D indisponível')).toHaveCount(0);
  const pos = async () => {
    await button('Ajustes').click();
    const value = await page.locator('.tour-card output').innerText();
    await button('Fechar painel').click();
    return value;
  };
  const before = await pos();
  const size = page.viewportSize()!;
  const x = size.width * 0.56,
    y = size.height * 0.52;
  if (info.project.name === 'mobile') await page.touchscreen.tap(x, y);
  else await page.mouse.click(x, y);
  await page.waitForTimeout(2100);
  expect(await pos()).not.toBe(before);
  await button('Mudar local').click();
  await page.getByLabel('Buscar destino').fill('Ranchão do Pescador');
  await page.locator('.tour-result').first().click();
  await expect(page.locator('.tour-card')).toContainText('237');
  await expect(page.locator('.tour-card')).toContainText('Overture Maps');
  await button('Ir para este local').click();
  await expect(page.locator('.tour-street')).toContainText('Baptistone', {
    timeout: 15000,
  });
  await page.screenshot({
    path: 'artifacts/comercio-' + info.project.name + '.png',
  });
  await button('Mudar local').click();
  await page.getByLabel('Buscar destino').fill('praça do samba');
  await page.locator('.tour-result').first().click();
  await button('Ir para este local').click();
  await expect(page.locator('.tour-near')).toContainText(/praça do samba/i, {
    timeout: 15000,
  });
  await page.screenshot({
    path: 'artifacts/praca-' + info.project.name + '.png',
  });
  expect(errors).toEqual([]);
});
