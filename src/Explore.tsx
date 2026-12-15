import { loadKit } from './street-kit';
import { useEffect, useRef, useState, useMemo } from 'react';
import { along, length } from '@turf/turf';
import { start, spawn, type Pose, type Report } from './promenade';
import type { Place } from './places';
import type { SceneData } from './urban-scene';
import { nearestNode, type StreetGraph } from './neighborhood';
import { bumps } from './elevation';
import { route, local, dist, geo } from './walk-world';
import { rail, board } from './transport';
import MiniMap from './MiniMap';
import type { Position2 } from './navigation';
import './explore.css';

type Destination = {
  name: string;
  point: Position2;
  place?: Place;
  train?: boolean;
  bump?: (typeof bumps)[number];
};
type Trip = { name: string; path: Position2[]; meters: number };
export type Save = Pose & { trip?: Trip };
const normalize = (s: string) =>
  s
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase();
function Info({ item }: { item: Destination }) {
  const f = item.place,
    p = f?.properties,
    bus = f && p?.category === 'onibus' ? board(f) : null;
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
        </a>{' '}
        ·{' '}
        <a href={rail.status} target="_blank" rel="noreferrer">
          Operação ↗
        </a>{' '}
        ·{' '}
        <a href={rail.next} target="_blank" rel="noreferrer">
          Próximo trem ↗
        </a>
      </>
    );
  if (item.bump)
    return (
      <p>
        Posição cadastrada no{' '}
        <a
          href={'https://www.openstreetmap.org/node/' + item.bump.id}
          target="_blank"
          rel="noreferrer"
        >
          OpenStreetMap ↗
        </a>
        . Altura, largura e pintura ilustrativas.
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
      </a>{' '}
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
  data,
  graph,
  places,
  initial,
  exit,
}: {
  data: SceneData;
  graph: StreetGraph;
  places: Place[];
  initial?: Save;
  exit: (s: Save) => void;
}) {
  const canvas = useRef<HTMLCanvasElement>(null),
    engine = useRef<ReturnType<typeof start> | null>(null);
  const [hud, setHud] = useState<Report>(),
    [menu, setMenu] = useState<'search' | 'options' | null>(null),
    [query, setQuery] = useState(''),
    [selected, select] = useState<Destination>(),
    [trip, setTrip] = useState<Trip | undefined>(initial?.trip),
    [error, setError] = useState(''),
    [note, setNote] = useState(''),
    [pins, setPins] = useState(true),
    [high, setHigh] = useState(innerWidth > 680);
  const [limited, setLimited] = useState(false);
  const begin = useRef(initial ?? spawn);
  useEffect(() => {
    const abort = new AbortController();
    const el = canvas.current!;
    el.addEventListener(
      'webglcontextlost',
      () =>
        setError('Conexão gráfica perdida. Volte ao mapa e tente novamente.'),
      { signal: abort.signal },
    );
    fetch(import.meta.env.BASE_URL + 'data/walk.json', { signal: abort.signal })
      .then((r) => {
        if (!r.ok) throw Error('Piso indisponível');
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
          setError('Falha ao abrir o passeio. ' + e.message);
      });
    return () => {
      abort.abort();
      engine.current?.dispose();
      engine.current = null;
    };
  }, [data, graph, places, initial]);
  useEffect(() => {
    engine.current?.pause(!!menu || !!error);
    setNote('');
  }, [menu, error]);
  function leave() {
    exit({ ...(engine.current?.pose() ?? begin.current), trip });
  }
  function close() {
    setMenu(null);
    select(undefined);
    setQuery('');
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
    const names = new Set<string>();
    for (const f of data.streets.features) {
      const name = f.properties?.name;
      if (!name || names.has(name)) continue;
      names.add(name);
      items.push({
        name,
        point: along(f, length(f) / 2).geometry.coordinates as Position2,
      });
    }
    for (const b of bumps)
      items.push({
        name: 'Lombada · ' + b.name,
        point: [b.lon, b.lat],
        bump: b,
      });
    return items;
  }, [data, places]);
  const here = local(hud?.position ?? spawn.position);
  const results = useMemo(
    () =>
      list
        .filter(
          (i) =>
            (!i.bump || normalize(query).includes('lomb')) &&
            normalize(
              i.name + ' ' + (i.place?.properties.address ?? ''),
            ).includes(normalize(query)),
        )
        .sort(
          (a, b) => dist(local(a.point), here) - dist(local(b.point), here),
        ),
    [list, query, here.x, here.z],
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
        ['referencia', 'comercio', 'servico', 'onibus'].includes(
          i.place.properties.category,
        ) &&
        dist(local(i.point), here) < 40,
    ) ??
    results.find((i) => i.place && dist(local(i.point), here) < 20);
  function visit(item: Destination) {
    const street = !item.place && !item.train && !item.bump;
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
      setNote('Sem conexão na rede de vias mapeada.');
      return;
    }
    e.path(r.path);
    setTrip({ ...r, name: item.name });
    close();
  }
  return (
    <section
      className="tour"
      aria-label="Passeio livre"
      onKeyDown={(e) => {
        if (e.key === 'Escape') {
          e.stopPropagation();
          if (menu) close();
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
                setMenu('search');
              }}
            >
              Mudar local
            </button>
            <button onClick={() => setMenu('options')}>Ajustes</button>
          </>
        )}
      </div>
      {error || !hud ? (
        <div className="tour-card" role="status">
          {error || 'Preparando ruas e fachadas…'}
        </div>
      ) : (
        <>
          <div className="tour-street">
            <small>KM 18　/　OSASCO</small>
            <strong>{hud.street}</strong>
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
                setMenu('search');
              }}
            >
              {nearby.name} · {Math.round(dist(local(nearby.point), here))} m ↗
            </button>
          )}
          <div className="tour-guide">
            Clique no chão para andar · WASD · Shift para correr · Arraste para
            olhar
          </div>
          <div className="tour-pad" inert={!!menu}>
            {[
              ['a', '←'],
              ['w', '↑'],
              ['s', '↓'],
              ['d', '→'],
              ['shift', 'Correr'],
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
              {menu === 'search' ? (
                selected ? (
                  <>
                    <h2>{selected.name}</h2>
                    <Info item={selected} />
                    <p>
                      Rota virtual até a via próxima. Não verifica acesso de
                      pedestres.
                    </p>
                    <button
                      className="tour-action"
                      onClick={() => guide(selected)}
                    >
                      Traçar rota a pé
                    </button>{' '}
                    <button onClick={() => visit(selected)}>
                      Ir para este local
                    </button>
                    <button
                      onClick={() => {
                        select(undefined);
                        setNote('');
                      }}
                    >
                      Voltar à busca
                    </button>
                  </>
                ) : (
                  <>
                    <h2>Explorar o bairro</h2>
                    <input
                      autoFocus
                      aria-label="Buscar destino"
                      placeholder="Rua, comércio ou transporte"
                      value={query}
                      onChange={(e) => setQuery(e.target.value)}
                    />
                    {!query && (
                      <>
                        <button onClick={() => setQuery('ônibus')}>
                          Ônibus
                        </button>{' '}
                        <button onClick={() => setQuery('lombada')}>
                          Lombadas
                        </button>{' '}
                        <button onClick={() => setQuery('praça')}>
                          Praças
                        </button>{' '}
                        <button onClick={() => select(list[0])}>Estação</button>
                      </>
                    )}
                    {!places.length && (
                      <p>
                        Catálogo de locais indisponível. Recarregue pelo mapa.
                      </p>
                    )}
                    {!results.length && <p>Nenhum destino encontrado.</p>}
                    {results.map((item, i) => (
                      <button
                        className="tour-result"
                        key={i}
                        onClick={() => select(item)}
                      >
                        {item.name}
                        <small>
                          {Math.round(dist(local(item.point), here))} m
                        </small>
                      </button>
                    ))}
                  </>
                )
              ) : (
                <>
                  <h2>Passeio livre</h2>
                  <label>
                    <input
                      type="checkbox"
                      checked={high}
                      onChange={(e) => {
                        setHigh(e.target.checked);
                        engine.current?.quality(e.target.checked);
                      }}
                    />{' '}
                    Sombras e mais detalhes
                  </label>
                  <label>
                    <input
                      type="checkbox"
                      checked={pins}
                      onChange={() => setPins(!pins)}
                    />{' '}
                    Mostrar local próximo
                  </label>
                  <p>
                    {hud.fps} FPS ·{' '}
                    {hud.fps ? (1000 / hud.fps).toFixed(1) : '—'} ms/quadro
                    <br />
                    {hud.calls} chamadas ·{' '}
                    {hud.triangles.toLocaleString('pt-BR')} triângulos ·{' '}
                    {hud.memory} geometrias
                  </p>
                  <output>{hud.position.join(', ')}</output>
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
                        setNote('Tela cheia indisponível neste navegador.');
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
        </a>{' '}
        · Overture Maps · Microsoft CDLA 2.0 · Mapzen / SRTM · Censo via
        Teraserv · Cena ilustrativa
      </small>
    </section>
  );
}
