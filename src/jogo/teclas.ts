/** Teclas que o Unreal acredita estarem apertadas. Sem isto, trocar de janela com W apertado deixa o personagem andando sozinho. */
const apertadas = new Map<string, number>();
const MOVIMENTO: [string, number][] = [["KeyW", 87], ["KeyA", 65], ["KeyS", 83], ["KeyD", 68], ["ShiftLeft", 16], ["Space", 32], ["ArrowUp", 38], ["ArrowLeft", 37], ["ArrowDown", 40], ["ArrowRight", 39]];

export function anota(e: KeyboardEvent) {
  if (e.type === "keydown") apertadas.set(e.code, e.keyCode);
  else apertadas.delete(e.code);
}
/** Solta para o jogo tudo o que estava apertado; com `todas`, solta também as teclas de movimento que podem ter sobrado de outra conexão. */
export function solta(todas = false) {
  const lista = new Map([...apertadas, ...(todas ? MOVIMENTO : [])]);
  apertadas.clear();
  for (const [code, keyCode] of lista) document.dispatchEvent(new KeyboardEvent("keyup", { code, keyCode, bubbles: true } as KeyboardEventInit));
}
