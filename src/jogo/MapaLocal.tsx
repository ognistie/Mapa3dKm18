import { memo, useEffect, useMemo, useState } from "react";
import type { Catalogo, Local } from "./catalogo";
import type { Estado } from "./ponte";

const Fundo = memo(function Fundo({ catalogo }: { catalogo: Catalogo }) {
  const d = useMemo(() => catalogo.ruas.flatMap((r) => r.linhas.map((l) => "M" + l.map(([x, y]) => `${x} ${-y}`).join("L"))).join(""), [catalogo]);
  const [bicis, setBicis] = useState<[number, number][]>([]);
  useEffect(() => { fetch(`${import.meta.env.BASE_URL}data/bicicletas.json`).then((r) => (r.ok ? r.json() : [])).then(setBicis, () => setBicis([])); }, []);
  return (
    <>
      <path d={"M" + catalogo.recorte.limite.map(([x, y]) => `${x} ${-y}`).join("L") + "Z"} className="mapa-borda" />
      {bicis.map(([x, y]) => <rect key={`${x} ${y}`} x={x - 4} y={-y - 4} width="8" height="8" className="mapa-bici" />)}
      <path d={d} className="mapa-rua" />
      {catalogo.locais.filter((l) => l.interior || l.grupo === "Transporte").map((l) => <circle key={l.id} cx={l.at[0]} cy={-l.at[1]} r="5" className={l.interior ? "mapa-loja" : "mapa-trem"} />)}
    </>
  );
});
export function MapaLocal({ catalogo, estado, alvo, aoVer }: { catalogo: Catalogo; estado: Estado; alvo: Local | null; aoVer(x: number, y: number): void }) {
  const [o, s, l, n] = catalogo.recorte.metros, lado = estado.aereo ? 700 : 230;
  const cx = Math.max(o + lado / 2, Math.min(l - lado / 2, estado.x)), cy = Math.max(s + lado / 2, Math.min(n - lado / 2, estado.y));
  return (
    <button
      className="hud-mapa" aria-label="Mapa do bairro. Clique para ver o ponto do alto."
      onClick={(e) => {
        if (e.detail === 0) return aoVer(estado.x, estado.y);
        const r = e.currentTarget.getBoundingClientRect();
        aoVer(cx + ((e.clientX - r.left) / r.width - 0.5) * lado, cy - ((e.clientY - r.top) / r.height - 0.5) * lado);
      }}
    >
      <svg viewBox={`${cx - lado / 2} ${-cy - lado / 2} ${lado} ${lado}`} aria-hidden="true">
        <Fundo catalogo={catalogo} />
        {alvo && <circle cx={alvo.at[0]} cy={-alvo.at[1]} r={lado / 34} className="mapa-alvo" />}
        <path d="M0-7 5 6 0 3-5 6Z" className="mapa-eu" transform={`translate(${estado.x} ${-estado.y}) rotate(${estado.giro + 90}) scale(${lado / 190})`} />
      </svg>
    </button>
  );
}
