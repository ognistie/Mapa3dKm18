import { useCallback, useEffect, useRef, useState, type RefObject } from "react";
import { Config, Flags, NumericParameters, PixelStreaming, TextParameters } from "@epicgames-ps/lib-pixelstreamingfrontend-ue5.7";
import { escreve, le, type Comando, type Estado } from "./ponte";
import { esperaLiso } from "./abertura";
import { anota, solta } from "./teclas";

export type Conexao = "conectando" | "abrindo" | "pronto" | "caiu";
export interface Medida { fps: number; mbps: number; perdidos: number; largura: number; altura: number; triangulos?: number; desenhos?: number }

/** Dono da conexão com o Unreal. O jogo só conta como pronto quando manda o primeiro estado e o vídeo já corre sem trancos. */
export function useJogo(servidor: string, tela: RefObject<HTMLDivElement | null>, aoReceber: { sel(id: string | null): void; aviso(titulo: string, corpo: string): void }) {
  const [conexao, setConexao] = useState<Conexao>("conectando");
  const [estado, setEstado] = useState<Estado | null>(null);
  const [medida, setMedida] = useState<Medida | null>(null);
  const [tentativa, setTentativa] = useState(0);
  const jogo = useRef<PixelStreaming | null>(null);
  const ouvinte = useRef(aoReceber);
  ouvinte.current = aoReceber;

  useEffect(() => {
    let vivo = true, cancela: (() => void) | null = null;
    const config = new Config({
      useUrlParams: false,
      initialSettings: {
        [TextParameters.SignallingServerUrl]: servidor,
        [Flags.AutoConnect]: true,
        [Flags.AutoPlayVideo]: true,
        [Flags.StartVideoMuted]: true,
        [Flags.HoveringMouseMode]: true,
        // Trocar a resolução durante a transmissão derrubou a placa de vídeo; ela fica fixa em scripts/local.mjs.
        [Flags.MatchViewportResolution]: false,
        [Flags.WaitForStreamer]: true,
        [Flags.AFKDetection]: false,
        [NumericParameters.MaxReconnectAttempts]: 100,
      },
    });
    const j = new PixelStreaming(config, { videoElementParent: tela.current! });
    jogo.current = j;
    j.addEventListener("videoInitialized", () => { if (vivo) setConexao((c) => (c === "pronto" ? c : "abrindo")); });
    j.addEventListener("webRtcDisconnected", () => { cancela?.(); cancela = null; if (vivo) { setConexao("caiu"); setEstado(null); } });
    let antes = { bytes: 0, t: 0 };
    j.addEventListener("statsReceived", (e) => {
      const v = e.data.aggregatedStats.inboundVideoStats, t = performance.now();
      const bytes = v.bytesReceived ?? 0, mbps = antes.t ? ((bytes - antes.bytes) * 8) / 1000 / (t - antes.t) : 0;
      antes = { bytes, t };
      if (vivo) setMedida({ fps: Math.round(v.framesPerSecond ?? 0), mbps, perdidos: v.framesDropped ?? 0, largura: v.frameWidth ?? 0, altura: v.frameHeight ?? 0 });
    });
    j.addResponseEventListener("km18", (texto: string) => {
      const m = le(texto);
      if (!m || !vivo) return;
      if (m.t === "estado") { setEstado(m.estado); cancela ??= esperaLiso(tela.current?.querySelector("video") ?? null, () => { if (vivo) setConexao("pronto"); }); }
      else if (m.t === "sel") ouvinte.current.sel(m.id);
      else ouvinte.current.aviso(m.titulo, m.corpo);
    });
    return () => { vivo = false; cancela?.(); jogo.current = null; j.disconnect(); };
  }, [servidor, tentativa, tela]);

  // Sinal de vida e limpeza das teclas ao perder o foco, para nada ficar apertado do lado do Unreal.
  useEffect(() => {
    if (conexao !== "pronto") return;
    const envia = (c: Comando) => jogo.current?.emitUIInteraction(escreve(c));
    const larga = () => { solta(); envia({ t: "solta" }); };
    const esconde = () => { if (document.hidden) larga(); };
    solta(true); envia({ t: "solta" }); envia({ t: "vivo" });
    const t = setInterval(() => envia({ t: "vivo" }), 1000);
    document.addEventListener("keydown", anota, true); document.addEventListener("keyup", anota, true);
    window.addEventListener("blur", larga); document.addEventListener("visibilitychange", esconde);
    return () => {
      clearInterval(t); document.removeEventListener("keydown", anota, true); document.removeEventListener("keyup", anota, true);
      window.removeEventListener("blur", larga); document.removeEventListener("visibilitychange", esconde);
    };
  }, [conexao]);

  const manda = useCallback((c: Comando) => { jogo.current?.emitUIInteraction(escreve(c)); }, []);
  const reconecta = useCallback(() => { setConexao("conectando"); setTentativa((t) => t + 1); }, []);
  return { conexao, estado, medida, manda, reconecta };
}
