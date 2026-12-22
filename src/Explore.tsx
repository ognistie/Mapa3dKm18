import Interior from "./Interior";
import { Community } from "./Community";
import { useWalkTools } from "./WalkTools";
import type { Territory } from "./Territory";
import { grade } from "./elevation";
import { loadKit } from "./street-kit";
import { useEffect, useRef, useState, useMemo } from "react";
import { along, length } from "@turf/turf";
import { start, spawn, type Pose, type Report } from "./promenade";
import type { Place } from "./places";
import type { SceneData } from "./urban-scene";
import { inside, nearestNode, type StreetGraph } from "./neighborhood";
import { bumps } from "./elevation";
import { route, local, dist, geo } from "./walk-world";
import { rail, board } from "./transport";
import MiniMap from "./MiniMap";
import type { Position2 } from "./navigation";
import "./explore.css";

type Destination = {
  name: string;
  point: Position2;
  place?: Place;
  node?: string;
  address?: boolean;
  train?: boolean;
  bump?: (typeof bumps)[number];
};
type Trip = { name: string; path: Position2[]; meters: number };
export type Save = Pose & { trip?: Trip };
const normalize = (s: string) =>
  s
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/\bavenida\b/g, "av")
    .replace(/\brua\b/g, "r");
function Info({ item }: { item: Destination }) {
  const f = item.place,
    p = f?.properties,
    bus = f && p?.category === "onibus" ? board(f) : null;
  if (item.train)
    return (
      <>
        <p>
          ViaMobilidade · Linha 8–Diamante
          <br />
          Corredor Júlio Prestes ↔ Amador Bueno
        </p>
        <strong>{rail.address}</strong>
        <p>
          Estação fora do recorte. O passeio termina na travessia da avenida,
          sem conexão validada até a entrada.
        </p>
        <p>
          Funcionamento, intervalos, chegadas e alertas indisponíveis aqui.
          Consulta em 14/12/2026.
        </p>
        <a href={rail.source} target="_blank" rel="noreferrer">
          Estação ↗
        </a>{" "}
        ·{" "}
        <a href={rail.status} target="_blank" rel="noreferrer">
          Operação ↗
        </a>{" "}
        ·{" "}
        <a href={rail.next} target="_blank" rel="noreferrer">
          Próximo trem ↗
        </a>
      </>
    );
  if (item.bump)
    return (
      <p>
        Posição cadastrada no{" "}
        <a
          href={"https://www.openstreetmap.org/node/" + item.bump.id}
          target="_blank"
          rel="noreferrer"
        >
          OpenStreetMap ↗
        </a>
        . Altura, largura e pintura ilustrativas.
      </p>
    );
  if (item.address)
    return (
      <p>
        IBGE · CNEFE 2022. Ponto de referência do endereço, com chegada na via
        próxima.
      </p>
    );
  if (!p) return <p>Referência da via no OpenStreetMap.</p>;
  return (
    <>
      <p>
        {p.address || p.referenceStreet} · {p.geometryPrecision}
      </p>
      {p.operator && <p>{p.operator}</p>}
      {p.hours && <p>Horário cadastrado · {p.hours}</p>}
      {p.phone && <p>{p.phone}</p>}
      <a href={p.source.url} target="_blank" rel="noreferrer">
        {p.source.name} ↗
      </a>{" "}
      · {p.source.accessedAt}
      {p.evidence.map((e) => (
        <p key={e.url}>
          <a href={e.url} target="_blank" rel="noreferrer">
            {e.title} ↗
          </a>
        </p>
      ))}
      <p>Vitrines ilustrativas. A posição indica a referência do cadastro.</p>
      {bus ? (
        <>
          <p>{bus.unavailable}</p>
          <a href={bus.url} target="_blank" rel="noreferrer">
            Consultar itinerários da CMTO ↗
          </a>
        </>
      ) : (
        <p>Entrada e funcionamento atual sem verificação.</p>
      )}
    </>
  );
}
export default function Explore({
  territory,
  data,
  graph,
  places,
  initial,
  exit,
}: {
  territory: Territory;
  data: SceneData;
  graph: StreetGraph;
  places: Place[];
  initial?: Save;
  exit: (s: Save) => void;
}) {
  const canvas = useRef<HTMLCanvasElement>(null),
    engine = useRef<ReturnType<typeof start> | null>(null);
  const [hud, setHud] = useState<Report>(),
    [menu, setMenu] = useState<"search" | "options" | null>(null),
    [query, setQuery] = useState(""),
    [selected, select] = useState<Destination>(),
    [trip, setTrip] = useState<Trip | undefined>(initial?.trip),
    [error, setError] = useState(""),
    [note, setNote] = useState(""),
    [pins, setPins] = useState(true),
    [high, setHigh] = useState(innerWidth > 680);
  const [limited, setLimited] = useState(false);
  const [favorites, setFavorites] = useState<string[]>(() => {
    try {
      const v = JSON.parse(localStorage.getItem("km18-stars") ?? "[]");
      return Array.isArray(v) ? v.filter((x) => typeof x === "string") : [];
    } catch {
      return [];
    }
  });
  const [onlyStars, stars] = useState(false);
  const [mode, setMode] = useState("dia");
  const identity = (i: Destination) =>
    i.place?.id ??
    (i.node ? "node:" + i.node : undefined) ??
    i.name + "@" + i.point.join(",");
  const [addresses, setAddresses] = useState<Destination[]>([]);
  const [addressError, setAddressError] = useState(false);
  useEffect(() => {
    const c = new AbortController();
    fetch(import.meta.env.BASE_URL + "data/addresses.json", {
      signal: c.signal,
    })
      .then((r) => {
        if (!r.ok) throw Error();
        return r.json();
      })
      .then((rows: [string, number, number][]) =>
        setAddresses(
          rows.map(([name, x, y]) => ({ name, point: [x, y], address: true })),
        ),
      )
      .catch(() => {
        if (!c.signal.aborted) setAddressError(true);
      });
    return () => c.abort();
  }, []);
  const begin = useRef(initial ?? spawn);
  useEffect(() => {
    const abort = new AbortController();
    const el = canvas.current!;
    el.addEventListener(
      "webglcontextlost",
      () =>
        setError("Conexão gráfica perdida. Volte ao mapa e tente novamente."),
      { signal: abort.signal },
    );
    fetch(import.meta.env.BASE_URL + "data/walk.json", { signal: abort.signal })
      .then((r) => {
        if (!r.ok) throw Error("Piso indisponível");
        return r.json();
      })
      .then(async (land) => {
        const kit = await loadKit(abort.signal).catch(() => {
          if (!abort.signal.aborted) setLimited(true);
          return null;
        });
        if (abort.signal.aborted) return;
        engine.current = start(
          el,
          data,
          land,
          places,
          graph,
          begin.current,
          setHud,
          kit,
        );
        if (initial?.trip) engine.current.path(initial.trip.path);
        el.focus({ preventScroll: true });
      })
      .catch((e) => {
        if (!abort.signal.aborted)
          setError("Falha ao abrir o passeio. " + e.message);
      });
    return () => {
      abort.abort();
      engine.current?.dispose();
      engine.current = null;
    };
  }, [data, graph, places, initial]);
  useEffect(() => {
    engine.current?.pause(!!menu || !!error);
    setNote("");
  }, [menu, error]);
  function leave() {
    exit({ ...(engine.current?.pose() ?? begin.current), trip });
  }
  function close() {
    setMenu(null);
    select(undefined);
    stars(false);
    setQuery("");
  }
  const list = useMemo(() => {
    const items: Destination[] = [
      { name: rail.name, train: true, point: rail.approach },
      ...places.map((place) => ({
        name: place.properties.name,
        point: place.geometry.coordinates,
        place,
      })),
    ];
    // The boundary can split a street into several pieces. Match the map picker.
    const longest = new Map<string, (typeof data.streets.features)[number]>();
    for (const f of data.streets.features) {
      const name = f.properties?.name;
      if (!name) continue;
      const previous = longest.get(name);
      if (!previous || length(f) > length(previous)) longest.set(name,f);
    }
    for (const [name,f] of longest) {
      items.push({
        name,
        point: along(f, length(f) / 2).geometry.coordinates as Position2,
      });
    }
    for (const b of bumps)
      items.push({
        name: "Lombada · " + b.name,
        point: [b.lon, b.lat],
        bump: b,
      });
    return items;
  }, [data, places]);
  const here = local(hud?.position ?? spawn.position);
  const pinnedNodes = useMemo(
    () =>
      favorites.flatMap((key) => {
        if (typeof key !== "string" || !key.startsWith("node:")) return [];
        const n = graph.get(key.slice(5));
        return n ? [{ name: n.name, point: n.position, node: n.id }] : [];
      }),
    [favorites, graph],
  );
  const results = useMemo(
    () =>
      (menu === "search" && (onlyStars || /\d/.test(query))
        ? list.concat(addresses, pinnedNodes)
        : list
      )
        .filter(
          (i) =>
            (!onlyStars || favorites.includes(identity(i))) &&
            (!i.bump || onlyStars || normalize(query).includes("lomb")) &&
            normalize(i.name + " " + (i.place?.properties.address ?? ""))
              .replace(/[^a-z0-9]+/g, " ")
              .includes(normalize(query).replace(/[^a-z0-9]+/g, " ")),
        )
        .sort(
          // O nome que começa pelo termo vem antes de menções no endereço.
          (a, b) =>
            Number(normalize(b.name).startsWith(normalize(query))) -
              Number(normalize(a.name).startsWith(normalize(query))) ||
            dist(local(a.point), here) - dist(local(b.point), here),
        ),
    [
      list,
      pinnedNodes,
      menu,
      addresses,
      favorites,
      onlyStars,
      query,
      here.x,
      here.z,
    ],
  );
  const [visited, setVisited] = useState(
    initial?.placeId
      ? { id: initial.placeId, position: initial.position }
      : undefined,
  );
  const active =
    visited && dist(local(visited.position), here) < 15
      ? list.find((i) => i.place?.id === visited.id)
      : undefined;
  const nearby =
    active ??
    results.find(
      (i) =>
        i.place &&
        ["referencia", "comercio", "servico", "onibus"].includes(
          i.place.properties.category,
        ) &&
        dist(local(i.point), here) < 40,
    ) ??
    results.find((i) => i.place && dist(local(i.point), here) < 20);
  function visit(item: Destination) {
    const street = !item.address && !item.place && !item.train && !item.bump;
    const hump = item.bump;
    const front = item.place && engine.current?.shops?.get(item.place.id);
    const focus = front
      ? geo(front)
      : hump
        ? geo({ x: hump.x - 12 * hump.dx, z: hump.z - 12 * hump.dz })
        : item.point;
    const node =
      nearestNode(
        graph,
        focus,
        street
          ? item.name
          : (hump?.name ?? item.place?.properties.referenceStreet),
      ) ?? nearestNode(graph, item.point);
    if (!node || !engine.current) return;
    const a = local(node.position),
      b =
        front ??
        local(
          street ? graph.get([...node.neighbors][0])!.position : item.point,
        );
    engine.current.go(node.position, Math.atan2(b.x - a.x, a.z - b.z));
    setVisited(
      item.place ? { id: item.place.id, position: node.position } : undefined,
    );
    engine.current.path([]);
    setTrip(undefined);
    close();
  }
  function guide(item: Destination) {
    const e = engine.current;
    if (!e) return;
    const r = route(graph, e.pose().position, item.point);
    if (!r) {
      setNote("Sem conexão na rede de vias mapeada.");
      return;
    }
    e.path(r.path);
    setTrip({ ...r, name: item.name });
    close();
  }
  function pick(point: Position2) {
    if (!inside(point)) {
      setMenu("search");
      setTimeout(() => setNote("Escolha um ponto dentro do KM 18."), 60);
      return;
    }
    const n = nearestNode(graph, point);
    if (!n) return;
    setMenu("search");
    select({ point: n.position, name: n.name, node: n.id });
  }
  function gps() {
    if (!navigator.geolocation) {
      setNote("GPS indisponível.");
      return;
    }
    navigator.geolocation.getCurrentPosition(
      ({ coords }) => {
        const p: Position2 = [coords.longitude, coords.latitude];
        if (!inside(p)) {
          setNote("Posição fora do KM 18.");
          return;
        }
        pick(p);
        setNote(
          "Via próxima ao GPS · precisão estimada de " +
            Math.round(coords.accuracy) +
            " m",
        );
      },
      () => setNote("Não foi possível acessar sua localização."),
      { timeout: 10000, enableHighAccuracy: true },
    );
  }
  const [interior, enterRoom] = useState(false);
  const tools = useWalkTools({
    graph,
    position: hud?.position ?? spawn.position,
    go: (p) => {
      const e = engine.current;
      if (e) e.go(p, e.pose().yaw);
    },
  });
  const retry = useRef(0);
  useEffect(() => {
    const e = engine.current;
    if (!trip || !hud || !e || menu || Date.now() < retry.current) return;
    const end = trip.path.at(-1);
    if (!end) return;
    if (dist(local(end), here) < 3) {
      e.path([]);
      setTrip(undefined);
      return;
    }
    if (trip.path.some((v) => dist(local(v), here) < 14)) return;
    retry.current = Date.now() + 3000;
    const r = route(graph, hud.position, end);
    if (r) {
      e.path(r.path);
      setTrip({ ...r, name: trip.name });
    } else {
      e.path([]);
      setTrip(undefined);
      setNote("Sem ligação com o destino.");
    }
  }, [hud, trip, menu, graph]);
  return (
    <section
      className="tour"
      aria-label="Passeio livre"
      onKeyDown={(e) => {
        if (e.key === "Escape") {
          e.stopPropagation();
          if (interior) enterRoom(false);
          else if (menu) close();
          else leave();
        }
      }}
    >
      <canvas
        inert={!!menu}
        ref={canvas}
        tabIndex={0}
        aria-label="Personagem em terceira pessoa"
      />
      <div className="tour-top">
        <button onClick={leave}>← Mapa</button>
        {hud && (
          <>
            <button
              onClick={() => {
                select(undefined);
                setMenu("search");
              }}
            >
              Mudar local
            </button>
            <button onClick={() => setMenu("options")}>Ajustes</button>
          </>
        )}
      </div>
      {error || !hud ? (
        <div className="tour-card" role="status">
          {error || "Preparando ruas e fachadas…"}
        </div>
      ) : (
        <>
          <div className="tour-street">
            <small>KM 18　/　OSASCO</small>
            <strong>
              {hud.street}
              {tools.tracking ? " · GPS" : ""}
            </strong>
            {limited && <small role="status">Mobiliário 3D indisponível</small>}
            {trip && (
              <button
                onClick={() => {
                  engine.current?.path([]);
                  setTrip(undefined);
                }}
              >
                {trip.name} · {trip.meters} m de rota ×
              </button>
            )}
          </div>
          <MiniMap
            onPick={pick}
            roads={data.streets}
            position={hud.position}
            heading={(hud.yaw * 180) / Math.PI}
            path={trip?.path}
          />
          {pins && nearby && !menu && (
            <button
              className="tour-near"
              onClick={() => {
                select(nearby);
                setMenu("search");
              }}
            >
              {nearby.name} · {Math.round(dist(local(nearby.point), here))} m ↗
            </button>
          )}
          <div className="tour-guide">
            Clique ou WASD para andar · Shift para correr · Arraste para olhar · Roda para zoom
          </div>
          <div className="tour-pad" inert={!!menu}>
            {[
              ["a", "←"],
              ["w", "↑"],
              ["s", "↓"],
              ["d", "→"],
              ["shift", "Correr"],
            ].map(([k, label]) => (
              <button
                key={k}
                onPointerDown={(e) => {
                  e.preventDefault();
                  e.currentTarget.setPointerCapture(e.pointerId);
                  engine.current?.keys.add(k);
                }}
                onLostPointerCapture={() => engine.current?.keys.delete(k)}
              >
                {label}
              </button>
            ))}
          </div>
          {menu && (
            <aside className="tour-card">
              <button
                className="tour-close"
                onClick={close}
                aria-label="Fechar painel"
              >
                ×
              </button>
              {menu === "search" ? (
                selected ? (
                  <>
                    <h2>{selected.name}</h2>
                    <Info item={selected} />
                    {selected.place?.properties.category === "comercio" && (
                      <button onClick={() => enterRoom(true)}>
                        Entrar na loja ilustrativa
                      </button>
                    )}
                    {interior && (
                      <Interior
                        name={selected.name}
                        leave={() => enterRoom(false)}
                      />
                    )}
                    <button
                      onClick={() => {
                        const key = identity(selected),
                          next = favorites.includes(key)
                            ? favorites.filter((x) => x !== key)
                            : [...favorites, key];
                        setFavorites(next);
                        try {
                          localStorage.setItem(
                            "km18-stars",
                            JSON.stringify(next),
                          );
                        } catch {
                          setNote("Favoritos apenas nesta sessão.");
                        }
                      }}
                    >
                      {favorites.includes(identity(selected))
                        ? "★ Remover favorito"
                        : "☆ Favoritar"}
                    </button>
                    {selected.place && (
                      <a
                        href={
                          "https://www.google.com/maps/search/?api=1&query=" +
                          selected.point[1] +
                          "," +
                          selected.point[0]
                        }
                        target="_blank"
                        rel="noreferrer"
                      >
                        Conferir ponto ↗
                      </a>
                    )}
                    <p>
                      Rota virtual até a via próxima. Não verifica acesso de
                      pedestres.
                    </p>
                    <button
                      className="tour-action"
                      onClick={() => guide(selected)}
                    >
                      Traçar rota a pé
                    </button>{" "}
                    <button onClick={() => visit(selected)}>
                      Ir para este local
                    </button>
                    <button
                      onClick={() => {
                        select(undefined);
                        setNote("");
                      }}
                    >
                      Voltar à busca
                    </button>
                  </>
                ) : (
                  <>
                    <h2>Explorar o bairro</h2>
                    <button onClick={gps}>Usar GPS</button>{" "}
                    <button
                      aria-pressed={onlyStars}
                      onClick={() => stars(!onlyStars)}
                    >
                      {onlyStars ? "Todos os destinos" : "★ Favoritos"}
                    </button>
                    <input
                      autoFocus
                      aria-label="Buscar destino"
                      placeholder="Rua, número cadastrado ou comércio"
                      value={query}
                      onChange={(e) => setQuery(e.target.value)}
                    />
                    {!query && (
                      <>
                        <button onClick={() => setQuery("ônibus")}>
                          Ônibus
                        </button>{" "}
                        <button onClick={() => setQuery("lombada")}>
                          Lombadas
                        </button>{" "}
                        <button onClick={() => setQuery("praça")}>
                          Praças
                        </button>{" "}
                        <button onClick={() => select(list[0])}>Estação</button>
                      </>
                    )}
                    {!places.length && (
                      <p>
                        Catálogo de locais indisponível. Recarregue pelo mapa.
                      </p>
                    )}
                    {addressError && <p>Endereços do IBGE indisponíveis.</p>}
                    {!results.length && <p>Nenhum destino encontrado.</p>}
                    {results.slice(0, 150).map((item, i) => (
                      <button
                        className="tour-result"
                        key={i}
                        onClick={() => select(item)}
                      >
                        <span>{item.name}
                          {item.place && <span className="result-source">{item.place.properties.source.name}</span>}
                        </span>
                        <small title="Distância em linha reta">
                          {Math.round(dist(local(item.point), here))} m
                        </small>
                      </button>
                    ))}
                  </>
                )
              ) : (
                <>
                  <h2>Passeio livre</h2>
                  {tools.controls}
                  <Community position={hud.position} />
                  <p>
                    Elevação aproximada ·{" "}
                    {Math.round(740 + grade(here.x, here.z))} m
                  </p>
                  <details>
                    <summary>Registrar alagamento neste ponto</summary>
                    <p>
                      Use a posição virtual apenas se corresponder ao local
                      observado. Relato pessoal sem validação, salvo neste
                      navegador.
                    </p>
                    <button
                      onClick={() => {
                        territory.change([
                          ...territory.entries,
                          {
                            id: Date.now(),
                            p: hud.position,
                            date: new Date().toLocaleDateString("pt-BR"),
                          },
                        ]);
                        territory.show([
                          ...new Set([...territory.shown, "local"]),
                        ]);
                      }}
                    >
                      Salvar relato local
                    </button>
                    <p>
                      {territory.message ||
                        `Relatos locais (${territory.entries.length}) · consulte Alagamentos no mapa`}
                    </p>
                  </details>
                  <label>
                    Ambiente{" "}
                    <select
                      aria-label="Ambiente"
                      value={mode}
                      onChange={(e) => {
                        setMode(e.target.value);
                        setNote("");
                        engine.current
                          ?.environment(e.target.value)
                          .then((msg) => {
                            if (msg) setNote(msg);
                          });
                      }}
                    >
                      <option value="dia">Dia</option>
                      <option value="noite">Noite</option>
                      <option value="chuva">Chuva simulada</option>
                      <option value="auto">Tempo regional</option>
                      <option value="ciclo">Ciclo de 2 minutos</option>
                    </select>
                  </label>
                  <p>
                    Ônibus em trajetos ARTESP GTFS 20261203 · circulação,
                    sinalização e ambiente simulados. Toque no minimapa para
                    escolher uma via.
                  </p>
                  <label>
                    <input
                      type="checkbox"
                      checked={high}
                      onChange={(e) => {
                        setHigh(e.target.checked);
                        engine.current?.quality(e.target.checked);
                      }}
                    />{" "}
                    Sombras e mais detalhes
                  </label>
                  <label>
                    <input
                      type="checkbox"
                      checked={pins}
                      onChange={() => setPins(!pins)}
                    />{" "}
                    Mostrar local próximo
                  </label>
                  <p>
                    {hud.fps} FPS ·{" "}
                    {hud.fps ? (1000 / hud.fps).toFixed(1) : "—"} ms/quadro
                    <br />
                    {hud.calls} chamadas ·{" "}
                    {hud.triangles.toLocaleString("pt-BR")} triângulos ·{" "}
                    {hud.memory} geometrias
                  </p>
                  <output>{hud.position.join(", ")}</output>
                  <p>Conferir esta posição no{" "}
                    <a target="_blank" rel="noreferrer" href={`https://www.google.com/maps/@?api=1&map_action=map&center=${hud.position[1]},${hud.position[0]}&zoom=19&basemap=satellite`}>Maps ↗</a>
                    {" · "}<a target="_blank" rel="noreferrer" href={`https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=${hud.position[1]},${hud.position[0]}&heading=${((hud.yaw*180/Math.PI)%360+360)%360}`}>Street View ↗</a>
                    {" · "}<a target="_blank" rel="noreferrer" href={`https://earth.google.com/web/search/${hud.position[1]},${hud.position[0]}`}>Google Earth ↗</a>
                  </p>
                  <p>
                    Relevo aproximado · Mapzen Terrain Tiles. Lombadas OSM com
                    dimensões ilustrativas. Fachadas, vegetação e dimensões
                    ilustrativas. Use o analógico direito ou arraste para olhar.
                  </p>
                  <button
                    onClick={() => {
                      engine.current?.go(spawn.position, spawn.yaw);
                      setVisited(undefined);
                      setTrip(undefined);
                      engine.current?.path([]);
                      close();
                    }}
                  >
                    Voltar ao início
                  </button>
                  <button
                    onClick={async () => {
                      try {
                        if (document.fullscreenElement)
                          await document.exitFullscreen();
                        else
                          await canvas.current!.parentElement!.requestFullscreen();
                      } catch {
                        setNote("Tela cheia indisponível neste navegador.");
                      }
                    }}
                  >
                    Tela cheia
                  </button>
                </>
              )}
              {note && <p role="status">{note}</p>}
            </aside>
          )}
        </>
      )}
      <small className="tour-credit">
        <a
          href="https://www.openstreetmap.org/copyright"
          target="_blank"
          rel="noreferrer"
        >
          © OSM
        </a>{" "}
        · km18.pdf · Overture Maps · Microsoft CDLA 2.0 · Alturas Google Open Buildings (CC BY 4.0) · Mapzen / SRTM · Censo via
        Teraserv · Cena ilustrativa
      </small>
    </section>
  );
}
