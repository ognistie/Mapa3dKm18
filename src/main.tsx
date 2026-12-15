import { createRoot } from "react-dom/client";
import { lazy, Suspense } from "react";
import App from "./App";
import "./styles.css";
import "./atlas.css";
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
