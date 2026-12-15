import { test, expect } from '@playwright/test';
test('passeio livre, rota, transporte e retorno', async ({ page }, info) => {
  test.setTimeout(120000);
  page.on('pageerror', (e) => console.error(e.message));
  page.on('console', (m) => {
    if (m.type() === 'error') console.log(m.text().slice(0, 170));
  });
  await page.goto('/');
  const button = (name: string) =>
    page.getByRole('button', { name, exact: true });
  await button('Passeio em terceira pessoa').click();
  await expect(page.locator('.tour-street')).toContainText('Antônio Zanco', {
    timeout: 30000,
  });
  await page.screenshot({
    path: 'artifacts/tour-' + info.project.name + '.png',
  });
  const pos = async () => {
    await button('Ajustes').click();
    console.log(await page.locator('.tour-card').innerText());
    const value = await page.locator('.tour-card output').innerText();
    await button('Fechar painel').click();
    return value;
  };
  const before = await pos();
  await page.keyboard.down('w');
  await page.waitForTimeout(2300);
  await page.keyboard.up('w');
  await page.waitForTimeout(800);
  const after = await pos();
  expect(after).not.toEqual(before);
  await button('Mudar local').click();
  const input = page.getByRole('textbox', { name: 'Buscar destino' });
  await input.fill('ônibus');
  await page.locator('.tour-result').first().click();
  await expect(page.locator('.tour-card')).toContainText('indisponíveis');
  await button('Voltar à busca').click();
  await input.fill('estação comandante');
  await page.locator('.tour-result').first().click();
  await expect(page.locator('.tour-card')).toContainText('5100');
  await button('Voltar à busca').click();
  await input.fill('Swift');
  await page.locator('.tour-result').first().click();
  await button('Traçar rota a pé').click();
  await expect(page.locator('.tour-street')).toContainText('m de rota');
  await button('← Mapa').click();
  await button('Retomar passeio').click();
  await expect(page.locator('.tour-street')).toContainText('m de rota', {
    timeout: 25000,
  });
  expect(await pos()).toEqual(after);
});
test('atalho de lombadas abre a via cadastrada', async ({ page }, info) => {
  test.setTimeout(110000);
  await page.goto('/');
  await page
    .getByRole('button', { name: 'Passeio em terceira pessoa' })
    .click();
  await expect(page.locator('.tour-street')).toContainText('Antônio Zanco', {
    timeout: 30000,
  });
  await page.screenshot({
    path: 'artifacts/tour-' + info.project.name + '.png',
  });
  await page.getByRole('button', { name: 'Mudar local' }).click();
  await page.getByRole('button', { name: 'Lombadas' }).click();
  await expect(page.locator('.tour-result')).toHaveCount(26);
  await page
    .locator('.tour-result')
    .filter({ hasText: 'Avenida Olavo Bilac' })
    .first()
    .click();
  await expect(page.locator('.tour-card a')).toHaveAttribute(
    'href',
    /openstreetmap.org\/node/,
  );
  await page.getByRole('button', { name: 'Ir para este local' }).click();
  await expect(page.locator('.tour-street')).toContainText('Olavo Bilac', {
    timeout: 15000,
  });
  await page.screenshot({
    path: 'artifacts/lombada-' + info.project.name + '.png',
  });
});
