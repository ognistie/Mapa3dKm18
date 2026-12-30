export interface Preferencias { sensibilidade: number; calma: boolean; ajudaVista: boolean; som: boolean }
const CHAVE = "km18.preferencias";
const PADRAO: Preferencias = { sensibilidade: 1, calma: false, ajudaVista: false, som: true };

export function lePreferencias(texto: string | null): Preferencias {
  try {
    const p = JSON.parse(texto ?? "{}") as Partial<Preferencias>;
    const s = Number(p.sensibilidade);
    return { sensibilidade: s >= 0.3 && s <= 2.5 ? s : PADRAO.sensibilidade, calma: p.calma === true, ajudaVista: p.ajudaVista === true, som: p.som !== false };
  } catch { return PADRAO; }
}
export const carrega = () => {
  const p = lePreferencias(localStorage.getItem(CHAVE));
  return localStorage.getItem(CHAVE) === null && matchMedia("(prefers-reduced-motion: reduce)").matches ? { ...p, calma: true } : p;
};
export const guarda = (p: Preferencias) => localStorage.setItem(CHAVE, JSON.stringify(p));
