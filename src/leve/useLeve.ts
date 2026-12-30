import { useCallback, useEffect, useRef, useState, type RefObject } from "react";
import type { Conexao, Medida } from "../jogo/useJogo";
import type { Comando, Estado } from "../jogo/ponte";
import type { Catalogo } from "../jogo/catalogo";
import type { Lugar, Motor } from "./motor";

type Nivel = 0 | 1 | 2;
const CHAVE = "km18.leve.nivel", ECO = "km18.leve.economia";
/** Navegador desenhando pelo processador, sem placa de vídeo. */
export const semPlaca = (placa: string) => /swiftshader|llvmpipe|softpipe|basic render|software/i.test(placa);
/** Primeira escolha de qualidade pela placa de vídeo; depois disso vale o que a pessoa escolher. */
export function nivelInicial(placa: string, nucleos: number, celular: boolean): Nivel {
  if (semPlaca(placa) || nucleos <= 2) return 0;
  if (/(RTX|RX [5-9]\d{3}|Arc|Apple M|GTX 1[06])/i.test(placa)) return 2;
  if (celular || /Mali|Adreno|PowerVR|HD Graphics|GMA|GT [1-7]\d0/i.test(placa)) return 0;
  return 1;
}
function placa() {
  const g = document.createElement("canvas").getContext("webgl2"); if (!g) return null;
  const e = g.getExtension("WEBGL_debug_renderer_info"), n = String(g.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : g.RENDERER)); g.getExtension("WEBGL_lose_context")?.loseContext(); return n;
}

/** Mesmo retorno de useJogo, mas o jogo roda aqui mesmo, na placa de vídeo do navegador, sem Unreal e sem transmissão. */
export function useLeve(tela: RefObject<HTMLDivElement | null>, aoReceber: { sel(id: string | null): void; aviso(titulo: string, corpo: string): void }) {
  const [conexao, setConexao] = useState<Conexao>("conectando"), [estado, setEstado] = useState<Estado | null>(null), [medida, setMedida] = useState<Medida | null>(null), [parte, setParte] = useState(0), [erro, setErro] = useState("");
  const [nivel, setNivel] = useState<Nivel | null>(null), [tentativa, setTentativa] = useState(0), economia = useRef(false), escolheu = useRef(false), motor = useRef<Motor | null>(null), lugar = useRef<Lugar | null>(null), ouvinte = useRef(aoReceber); ouvinte.current = aoReceber;
  useEffect(() => {
    const n = placa(); if (n === null) { setErro("Este navegador não tem WebGL 2. Atualize o navegador ou ligue a aceleração de vídeo nas configurações dele."); setConexao("caiu"); return; }
    const g = localStorage.getItem(CHAVE); economia.current = semPlaca(n) || localStorage.getItem(ECO) === "1"; if (semPlaca(n)) ouvinte.current.aviso("Navegador sem aceleração de vídeo", "O jogo abriu no modo econômico. Para melhorar muito, ligue a aceleração gráfica nas configurações do navegador, em Sistema, e abra de novo."); if (economia.current) { setNivel(0); return; } setNivel(g === "0" || g === "1" || g === "2" ? (Number(g) as Nivel) : nivelInicial(n, navigator.hardwareConcurrency || 4, matchMedia("(pointer: coarse)").matches));
  }, []);
  useEffect(() => {
    if (nivel === null || !tela.current) return; let vivo = true, m: Motor | null = null, t = 0; setConexao("abrindo"); setParte(0); setErro("");
    const falha = (e: unknown) => { console.error(e); if (vivo) { setErro(e instanceof Error ? e.message : String(e)); setConexao("caiu"); } };
    void import("./motor").then(async ({ Motor }) => {
      const nomes = fetch(`${import.meta.env.BASE_URL}data/catalogo.json`).then((r) => r.json() as Promise<Catalogo>).catch(() => null);
      m = await Motor.cria(tela.current!, nivel, lugar.current, { estado: (e) => vivo && setEstado(e), sel: (id) => ouvinte.current.sel(id), aviso: (a, b) => ouvinte.current.aviso(a, b), progresso: (p) => vivo && setParte(p), caiu: (x) => { if (m) lugar.current = m.lugar; falha(x); }, pesado: () => { if (!vivo || !m || escolheu.current) return; lugar.current = m.lugar; if (nivel === 0) { economia.current = true; localStorage.setItem(ECO, "1"); ouvinte.current.aviso("Modo econômico", "Tirei as sombras e encurtei o alcance para o jogo ficar fluido neste computador. Escolher uma qualidade em Ajustes desfaz."); setTentativa((x) => x + 1); return; } ouvinte.current.aviso("Qualidade ajustada", "Baixei um nível para o jogo ficar fluido neste computador. Em Ajustes dá para voltar."); localStorage.setItem(CHAVE, String(nivel - 1)); setNivel((nivel - 1) as Nivel); } }, economia.current);
      if (!vivo) { m.fecha(); return; } motor.current = m; if (import.meta.env.DEV) (window as unknown as { km18: Motor }).km18 = m; setConexao("pronto"); const c = await nomes; if (c && vivo) m.poeNomes(c.locais.map((l) => ({ id: l.id, nome: l.nome, destaque: !!l.interior || l.grupo === "Transporte" })));
      t = window.setInterval(() => { if (!m) return; const d = m.m.medida, k = m.m.gl.domElement; setMedida({ fps: d.fps, mbps: 0, perdidos: 0, largura: k.width, altura: k.height, triangulos: d.triangulos, desenhos: d.desenhos }); }, 1000);
    }).catch(falha);
    return () => { vivo = false; clearInterval(t); if (m) lugar.current = m.lugar; motor.current = null; m?.fecha(); setEstado(null); };
  }, [nivel, tentativa, tela]);
  const manda = useCallback((c: Comando) => { if (c.t === "q") { escolheu.current = true; localStorage.setItem(CHAVE, String(c.nivel)); if (economia.current) { economia.current = false; localStorage.removeItem(ECO); setTentativa((x) => x + 1); } setNivel(c.nivel); } else motor.current?.manda(c); }, []);
  const reconecta = useCallback(() => setTentativa((x) => x + 1), []);
  return { conexao, estado, medida, manda, reconecta, parte, erro };
}
