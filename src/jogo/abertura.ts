/** Os primeiros quadros do jogo saem aos trancos, enquanto o bairro termina de carregar. A tela de espera só sai quando o vídeo corre liso. */
export const TRANCO = 60, LISO = 900, LIMITE = 5000;

/** Momento (ms) em que o vídeo passou `LISO` sem nenhum intervalo maior que `TRANCO`; null se ainda não passou. */
export function ficouLiso(quadros: readonly number[]): number | null {
  let inicio = quadros[0];
  for (let i = 1; i < quadros.length; i++) {
    if (quadros[i] - quadros[i - 1] > TRANCO) inicio = quadros[i];
    if (quadros[i] - inicio >= LISO) return quadros[i];
  }
  return null;
}

/** Chama `pronto` uma vez: com o vídeo liso ou, no máximo, depois de `LIMITE`. Devolve como cancelar. */
export function esperaLiso(video: HTMLVideoElement | null, pronto: () => void): () => void {
  let ativo = true;
  const quadros: number[] = [];
  const fim = () => { if (!ativo) return; ativo = false; clearTimeout(prazo); pronto(); };
  const prazo = setTimeout(fim, LIMITE);
  const quadro = (t: number) => {
    if (!ativo) return;
    quadros.push(t);
    if (ficouLiso(quadros) !== null) fim(); else video?.requestVideoFrameCallback(quadro);
  };
  if (video && "requestVideoFrameCallback" in video) video.requestVideoFrameCallback(quadro);
  return () => { ativo = false; clearTimeout(prazo); };
}
