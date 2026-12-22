import { useEffect, useRef, useState } from "react";
import {
  Config,
  Flags,
  NumericParameters,
  PixelStreaming,
  TextParameters,
} from "@epicgames-ps/lib-pixelstreamingfrontend-ue5.7";
import "./jogo.css";

// O Unreal roda neste computador (npm run local) e chega aqui como vídeo interativo.
export default function Jogo({ servidor }: { servidor: string }) {
  const tela = useRef<HTMLDivElement>(null);
  const [estado, setEstado] = useState<"abrindo" | "pronto" | "caiu">("abrindo");
  const [tentativa, setTentativa] = useState(0);
  useEffect(() => {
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
    const jogo = new PixelStreaming(config, { videoElementParent: tela.current! });
    jogo.addEventListener("videoInitialized", () => {
      setEstado("pronto");
      tela.current?.focus();
    });
    jogo.addEventListener("webRtcDisconnected", () => setEstado("caiu"));
    return () => jogo.disconnect();
  }, [servidor, tentativa]);
  return (
    <div className="app-shell jogo">
      <header className="topbar">
        <a className="brand" href="./" aria-label="KM 18 — início">
          <span>
            KM 18<span className="brand-sub">OBSERVATÓRIO TERRITORIAL</span>
          </span>
        </a>
        <a className="history-toggle" href="?mapa">
          Mapa e alagamentos
        </a>
      </header>
      <main>
        <div className="jogo-tela" ref={tela} tabIndex={0} aria-label="KM 18 em 3D. Use WASD para andar e arraste para olhar." />
        {estado !== "pronto" && (
          <div className="map-status" role="status">
            {estado === "abrindo" ? "Abrindo o bairro… a primeira vez demora mais." : "A conexão com o jogo caiu."}
            {estado === "caiu" && (
              <button
                onClick={() => {
                  setEstado("abrindo");
                  setTentativa((t) => t + 1);
                }}
              >
                Conectar de novo
              </button>
            )}
          </div>
        )}
      </main>
    </div>
  );
}
