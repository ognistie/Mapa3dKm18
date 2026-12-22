import { createRoot } from "react-dom/client";
import { lazy, Suspense } from "react";
import App from "./App";
import "./styles.css";
import "./atlas.css";
import "./identidade.css";
const Atelier = lazy(() => import("./Atelier"));
// Só existe no site local (npm run local); no site publicado o passeio continua em Three.js.
const servidor: string | undefined = import.meta.env.VITE_JOGO;
const Jogo = import.meta.env.VITE_JOGO ? lazy(() => import("./Jogo")) : null;
const rota = new URLSearchParams(location.search);
createRoot(document.getElementById("root")!).render(
  Jogo && servidor && !["mapa", "atelier"].some((r) => rota.has(r)) && !location.hash ? (
    <Suspense fallback={<p>Abrindo o KM 18…</p>}>
      <Jogo servidor={servidor} />
    </Suspense>
  ) : rota.has("atelier") ? (
    <Suspense fallback={<p>Carregando ateliê 3D…</p>}>
      <Atelier />
    </Suspense>
  ) : (
    <App />
  ),
);

if (import.meta.env.PROD && "serviceWorker" in navigator)
  navigator.serviceWorker
    .register(import.meta.env.BASE_URL + "sw.js")
    .catch((e) => console.warn("Modo offline indisponível", e));
