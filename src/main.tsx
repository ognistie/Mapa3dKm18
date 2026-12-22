import { createRoot } from "react-dom/client";
import { lazy, Suspense } from "react";
import App from "./App";
import "./styles.css";
import "./atlas.css";
import "./identidade.css";
const Atelier = lazy(() => import("./Atelier"));
createRoot(document.getElementById("root")!).render(
  new URLSearchParams(location.search).has("atelier") ? (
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
