import { expect, test, type Page } from '@playwright/test';
import type { Motor } from '../../src/leve/motor';

type Jogo = Window & { km18: Motor };
/** Só o que os testes precisam ver por dentro do motor. */
interface Dentro { p: { x: number; y: number; z: number }; v: number; mov: string; acao: { texto: string } | null; loja: { nome: string } | null; pula_para(x: number, z: number, g: number): Promise<void>; bicis: { x: number; z: number }[]; cy: number }
const ve = (p: Page) => p.evaluate(() => { const k = (window as unknown as Jogo).km18 as unknown as Dentro; return { x: k.p.x, z: k.p.z, v: k.v, mov: k.mov, acao: k.acao?.texto ?? '', loja: k.loja?.nome ?? '' }; });
const segura = async (p: Page, tecla: string, ms: number) => { await p.keyboard.down(tecla); await p.waitForTimeout(ms); await p.keyboard.up(tecla); };

// no Windows usa a placa de vídeo de verdade; nos outros sistemas vale o modo econômico, pelo processador
test.use(process.platform === 'win32' ? { channel: 'chromium', launchOptions: { args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] } } : {});
test.describe.configure({ timeout: 90_000 });
test.beforeEach(async ({ page }) => {
  await page.addInitScript(() => { localStorage.setItem('km18.leve.nivel', '0'); localStorage.setItem('km18.preferencias', '{"ajudaVista":true}'); });
});
async function abre(page: Page) {
  const erros: string[] = []; page.on('pageerror', (e) => erros.push(e.message));
  await page.goto('/?leve'); await expect(page.locator('.hud[data-pronto="true"]')).toBeVisible({ timeout: 60_000 }); return erros;
}

test('versão leve: abre sozinha, anda, entra na loja e pedala', async ({ page, isMobile }) => {
  test.skip(isMobile, 'o toque tem teste próprio'); const erros = await abre(page), a = await ve(page);
  await page.locator('[aria-label^="KM 18 em 3D"]').focus(); await segura(page, 'w', 2500); const b = await ve(page); expect(Math.hypot(b.x - a.x, b.z - a.z)).toBeGreaterThan(1);
  await page.evaluate(async () => { const k = (window as unknown as Jogo).km18 as unknown as Dentro, q = (window as unknown as Jogo).km18.m.I.interiores.find((i) => i.nome.includes('Senzala'))!; await k.pula_para(q.centro[0], -q.centro[1], 0); });
  await expect.poll(async () => (await ve(page)).loja).toContain('Senzala'); await expect(page.getByText('Nova Senzala Restaurante').first()).toBeVisible();
  await page.evaluate(async () => { const k = (window as unknown as Jogo).km18 as unknown as Dentro, c = k.bicis[0]; await k.pula_para(c.x + 1, c.z - 0.6, 0); });
  await expect.poll(async () => (await ve(page)).acao).toBe('Pedalar'); await page.keyboard.press('e'); await expect.poll(async () => (await ve(page)).mov).toBe('pedalando');
  const c = await ve(page); await segura(page, 'w', 2500); const d = await ve(page); expect(Math.hypot(d.x - c.x, d.z - c.z)).toBeGreaterThan(1); expect(erros).toEqual([]);
});

test('versão leve: dirige de frente e sai do carro', async ({ page, isMobile }) => {
  test.skip(isMobile, 'o toque tem teste próprio'); const erros = await abre(page);
  await page.evaluate(async () => { const m = (window as unknown as Jogo).km18, k = m as unknown as Dentro; await k.pula_para(-60, -60, 1.6); const c = m.m.carroPerto(k.p.x, k.p.z, 60)!; await k.pula_para(c.x + Math.sin(c.giro) * 1.6, c.z + Math.cos(c.giro) * 1.6, 0); });
  await expect.poll(async () => (await ve(page)).acao).toBe('Dirigir'); await page.locator('[aria-label^="KM 18 em 3D"]').focus(); await page.keyboard.press('e'); await expect.poll(async () => (await ve(page)).mov).toBe('dirigindo');
  const a = await ve(page); await segura(page, 'w', 2000); const b = await ve(page); expect(Math.hypot(b.x - a.x, b.z - a.z)).toBeGreaterThan(1.5);
  await segura(page, ' ', 1500); await expect.poll(async () => (await ve(page)).acao).toBe('Sair do carro'); await page.keyboard.press('e'); await expect.poll(async () => (await ve(page)).mov).toBe('a pe'); expect(erros).toEqual([]);
});

test('versão leve: chuva junta água e a troca de qualidade mantém o lugar', async ({ page }) => {
  const erros = await abre(page); await page.getByRole('button', { name: 'Chuva' }).click(); await page.getByRole('button', { name: 'Temporal' }).click();
  await expect(page.getByText(/Já choveram (?!0,0)/)).toBeVisible({ timeout: 30_000 }); await expect(page.getByText('não serve como alerta')).toBeVisible();
  const a = await ve(page); await page.getByRole('button', { name: 'Ajustes' }).click(); const g = page.getByRole('group', { name: 'Qualidade da imagem' }); await g.getByRole('button').nth(1).click();
  await expect(page.locator('.hud[data-pronto="true"]')).toBeVisible({ timeout: 60_000 }); await expect.poll(() => page.evaluate(() => (window as unknown as Jogo).km18.m.nivel), { timeout: 60_000 }).toBe(1);
  const b = await ve(page); expect(Math.hypot(b.x - a.x, b.z - a.z)).toBeLessThan(3); expect(erros).toEqual([]);
});

test('versão leve: o som espera o primeiro toque e desliga em Ajustes', async ({ page, isMobile }) => {
  test.skip(isMobile, 'mesmo código do computador');
  // o Playwright marca a página como já tocada ao inspecioná-la; aqui ela começa como a de quem acabou de abrir
  await page.addInitScript(() => Object.defineProperty(Navigator.prototype, 'userActivation', { get: () => ({ hasBeenActive: false, isActive: false }) }));
  const erros = await abre(page), som = () => page.evaluate(() => (window as unknown as Jogo).km18.som.nivel); expect(await som()).toBe(0);
  await page.locator('[aria-label^="KM 18 em 3D"]').focus(); await page.keyboard.press('w'); await expect.poll(som).toBeGreaterThan(0.003);
  await page.getByRole('button', { name: 'Ajustes' }).click(); const caixa = page.getByLabel('Som da rua, dos passos e da chuva'); await expect(caixa).toBeChecked(); await caixa.uncheck(); await expect.poll(som).toBe(0);
  await caixa.check(); await expect.poll(som).toBeGreaterThan(0.003); expect(erros).toEqual([]);
});

test('versão leve: anda com o dedo no celular', async ({ page, isMobile }) => {
  test.skip(!isMobile, 'só no celular'); const erros = await abre(page), a = await ve(page), t = await page.context().newCDPSession(page), y = 560;
  await t.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: 90, y }] }); await t.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: 90, y: y - 60 }] }); await page.waitForTimeout(2500); await t.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  const b = await ve(page); expect(Math.hypot(b.x - a.x, b.z - a.z)).toBeGreaterThan(1); expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true); expect(erros).toEqual([]);
});
