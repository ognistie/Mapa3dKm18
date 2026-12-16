import { useEffect, useState } from "react";
import type { Map as Libre, GeoJSONSource } from "maplibre-gl";
import { inside } from "./neighborhood";
import type { Position2 } from "./navigation";
import type { FeatureCollection } from "geojson";
export const layers = {
  planta: "Comparar com a planta do KM 18",
  inundacao: "Suscetibilidade a inundação",
  agua: "Cursos de água",
  relevo: "Curvas de nível",
  local: "Meus relatos",
  historico: "Trecho aproximado · 2011",
  fluxo: "Simular escoamento",
};
type Entry = { id: number; p: Position2; date: string };
export function useTerritory() {
  const [shown, show] = useState<string[]>([]);
  const [entries, save] = useState<Entry[]>(() => {
    try {
      const data = JSON.parse(localStorage.getItem("km18-notes") || "[]");
      return Array.isArray(data)
        ? data.filter(
            (e) =>
              e &&
              Array.isArray(e.p) &&
              e.p.length === 2 &&
              e.p.every(Number.isFinite) &&
              inside(e.p) &&
              typeof e.date === "string" &&
              Number.isFinite(e.id),
          )
        : [];
    } catch {
      return [];
    }
  });
  const [message, status] = useState("");
  const [data, setData] = useState<FeatureCollection>();
  useEffect(() => {
    if (data || !shown.some((k) => k !== "local" && k !== "planta")) return;
    const c = new AbortController();
    fetch(import.meta.env.BASE_URL + "data/territory.geojson", {
      signal: c.signal,
    })
      .then((r) => {
        if (!r.ok) throw Error();
        return r.json();
      })
      .then(setData)
      .catch(() => {
        if (!c.signal.aborted)
          status("Camadas indisponíveis. Desmarque e tente novamente.");
      });
    return () => c.abort();
  }, [shown, data]);
  const [rain, setRain] = useState(20);
  const [flow, updateFlow] = useState<FeatureCollection["features"]>([]);
  const simulate = shown.includes("fluxo");
  useEffect(() => {
    updateFlow([]);
    if (!simulate) return;
    const worker = new Worker(new URL("./flow.worker.ts", import.meta.url), {
      type: "module",
    });
    worker.onmessage = (e) => updateFlow(e.data);
    worker.onerror = () => status("Falha na simulação de relevo.");
    worker.postMessage(rain);
    return () => worker.terminate();
  }, [simulate, rain]);
  function change(next: Entry[]) {
    try {
      localStorage.setItem("km18-notes", JSON.stringify(next));
      save(next);
      status("");
    } catch {
      status("O navegador impediu a gravação local.");
    }
  }
  return { shown, show, entries, change, message, data, flow, rain, setRain };
}
export type Territory = ReturnType<typeof useTerritory>;
export function Layers({ t }: { t: Territory }) {
  return (
    <section className="km-layers">
      <h3>Território</h3>
      {t.shown.includes("planta") && (
        <p>km18.pdf · Use a vista superior e aproxime o mapa. Vias em azul,
          muros em laranja e edificações em roxo. Alinhamento aproximado,
          com desvios de até 5,8 m nos pontos conferidos.</p>
      )}
      {t.shown.includes("fluxo") && (
        <label>
          Chuva hipotética · {t.rain} mm
          <input
            type="range"
            min={0}
            max={100}
            step={5}
            value={t.rain}
            onChange={(e) => t.setRain(+e.target.value)}
          />
          <p>
            Círculos azuis maiores representam maior concentração relativa em
            depressões. Grade de 30 m, retenção arbitrária de 4 mm, sem galerias
            e sem saída externa. Experimento educativo sem previsão de risco ou
            profundidade.
          </p>
        </label>
      )}
      {t.shown.includes("historico") && (
        <p>
          Laranja · trecho provável da Av. Comandante Sampaio. Cruzamentos
          atuais aproximados do documento de 2011. Nome da rua de origem
          divergente. Sem coordenada de evento verificada.
        </p>
      )}
      {Object.entries(layers).map(([k, label]) => (
        <label className="layer" key={k}>
          {label}
          <input
            type="checkbox"
            checked={t.shown.includes(k)}
            onChange={(e) =>
              t.show(
                e.target.checked
                  ? [...t.shown, k]
                  : t.shown.filter((v) => v !== k),
              )
            }
          />
        </label>
      ))}
      {t.shown.includes("inundacao") && (
        <p>
          <b style={{ color: "#a32451" }}>● Alta</b>　
          <b style={{ color: "#975509" }}>● Média</b>　
          <b style={{ color: "#237055" }}>● Baixa</b>
        </p>
      )}
      <p className="hint">
        SGB / IPT · 2015 · 1:25.000. Água em azul e curvas de 725, 750 e 775 m
        em marrom. Suscetibilidade histórica não indica condição atual.
      </p>
      <p>
        Registre no passeio em Ajustes. Relatos sem validação, salvos só neste
        navegador.
      </p>
      {t.entries.map((e) => (
        <p key={e.id}>
          {e.date} · {e.p.map((x) => x.toFixed(5)).join(", ")}{" "}
          <button
            onClick={() => t.change(t.entries.filter((v) => v.id !== e.id))}
          >
            Excluir
          </button>
        </p>
      ))}
      {t.message}
    </section>
  );
}
export function useOverlay(m: Libre | null, ready: boolean, t: Territory) {
  const compare = t.shown.includes("planta");
  useEffect(() => {
    if (!m || !ready) return;
    const kinds = ["edificações", "muros", "vias"];
    if (m.getSource("plan-lines")) {
      for (const kind of kinds)
        m.setLayoutProperty("plan-lines-" + kind, "visibility", compare ? "visible" : "none");
    } else if (compare) {
      m.addSource("plan-lines", {
        type: "geojson",
        data: new URL(import.meta.env.BASE_URL + "data/plan-lines.geojson", document.baseURI).href,
        attribution: "km18.pdf · alinhamento aproximado",
        tolerance: 0.15,
      });
      for (const kind of kinds) {
        const color = kind === "vias" ? "#087ff5" : kind === "muros" ? "#f17520" : "#692eb5";
        m.addLayer({
          id: "plan-lines-" + kind,
          type: "line",
          source: "plan-lines",
          filter: ["==", ["get", "kind"], kind],
          minzoom: kind === "vias" ? 0 : 16,
          paint: { "line-color": color, "line-width": kind === "vias" ? 2 : 1.25 },
        });
      }
    }
  }, [m, ready, compare]);
  useEffect(() => {
    if (!m || !ready) return;
    const data: FeatureCollection = {
      type: "FeatureCollection",
      features: [
        ...t.flow,
        ...(t.data?.features ?? []).filter((f) =>
          t.shown.includes(f.properties?.layer),
        ),
        ...t.entries
          .filter(() => t.shown.includes("local"))
          .map((e) => ({
            type: "Feature" as const,
            geometry: { type: "Point" as const, coordinates: e.p },
            properties: { layer: "local" },
          })),
      ],
    };
    const old = m.getSource("territory") as GeoJSONSource | undefined;
    if (old) {
      old.setData(data);
      return;
    }
    m.addSource("territory", { type: "geojson", data });
    m.addLayer({
      id: "flood-zone",
      type: "fill",
      source: "territory",
      filter: ["==", ["get", "layer"], "inundacao"],
      paint: {
        "fill-color": [
          "match",
          ["get", "label"],
          "Alta",
          "#dd2363",
          "Media",
          "#ffac26",
          "#46cb91",
        ],
        "fill-opacity": 0.54,
      },
    });
    for (const [id, color] of [
      ["agua", "#169aff"],
      ["relevo", "#91461d"],
    ])
      m.addLayer({
        id: "terrain-" + id,
        type: "line",
        source: "territory",
        filter: ["==", ["get", "layer"], id],
        paint: { "line-color": color, "line-width": id === "agua" ? 4 : 2 },
      });
    m.addLayer({
      id: "flow",
      source: "territory",
      type: "circle",
      filter: ["==", ["get", "layer"], "fluxo"],
      paint: {
        "circle-color": "#0874f9",
        "circle-opacity": 0.76,
        "circle-radius": ["*", 2, ["get", "weight"]],
      },
    });
    m.addLayer({
      id: "history-line",
      source: "territory",
      type: "line",
      filter: ["==", ["get", "layer"], "historico"],
      paint: {
        "line-color": "#f47616",
        "line-width": 6,
        "line-dasharray": [2, 1],
      },
    });
    m.addLayer({
      id: "private-notes",
      source: "territory",
      type: "circle",
      filter: ["==", ["get", "layer"], "local"],
      paint: {
        "circle-radius": 8,
        "circle-color": "#8848bf",
        "circle-stroke-width": 2,
        "circle-stroke-color": "white",
      },
    });
  }, [m, ready, t.flow, t.data, t.shown, t.entries]);
}
