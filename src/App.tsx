import {Monitor} from './Monitor'
import {Layers,useTerritory} from './Territory'
import { lazy, Suspense, useEffect, useMemo, useRef, useState } from "react";
import {
  filterRecords,
  loadCatalog,
  type Filters,
  type RecordItem,
} from "./data";
import Weather from "./WeatherCard";
const OpenMap = lazy(() => import("./OpenMap"));
export default function App() {
  const territory=useTerritory()
  const [historyOpen, setHistoryOpen] = useState(false);
  const [records, setRecords] = useState<RecordItem[]>([]);
  const [loadState, setLoadState] = useState<"loading" | "ready" | "error">(
    "loading",
  );
  const [loadError, setLoadError] = useState("");
  const [reload, setReload] = useState(0);
  const [filters, setFilters] = useState<Filters>({
    phenomenon: "todos",
    validation: "todos",
    history: true,
    susceptibility: true,
  });
  const [selected, setSelected] = useState<string | null>(null);
  const [reset, setReset] = useState(0);
  const [tilted, setTilted] = useState(true);
  const detail = useRef<HTMLElement>(null);
  useEffect(() => {
    const controller = new AbortController();
    setLoadState("loading");
    loadCatalog(controller.signal)
      .then((data) => {
        setRecords(data);
        setLoadState("ready");
      })
      .catch((e) => {
        if (!controller.signal.aborted) {
          setLoadError(
            e instanceof Error ? e.message : "Falha ao ler catálogo.",
          );
          setLoadState("error");
        }
      });
    return () => controller.abort();
  }, [reload]);
  const visible = useMemo(
    () => filterRecords(records, filters),
    [records, filters],
  );
  const current = visible.find((r) => r.id === selected);
  function choose(id: string) {
    setHistoryOpen(true);
    setSelected(id);
    requestAnimationFrame(() => detail.current?.focus());
  }

  return (
    <div className="app-shell">
      <a
        className="skip-link"
        href="#catalog"
        onClick={() => setHistoryOpen(true)}
      >
        Ir para o catálogo
      </a>
      <header className="topbar">
        <a className="brand" href="./" aria-label="KM 18 — início">
          <span className="brand-mark">
            18<span>⌁</span>
          </span>
          <span>
            KM 18<span className="brand-sub">OBSERVATÓRIO TERRITORIAL</span>
          </span>
        </a>
        <div className="location">
          OSASCO <span>/</span> SÃO PAULO
        </div>
        <div className="topbar-tools">
          {import.meta.env.VITE_JOGO && (
            <a className="history-toggle" href="./">
              Voltar ao 3D
            </a>
          )}
          <a className="history-toggle" href="?atelier">
            Ateliê 3D
          </a>
          <Weather />
          <button
            className="history-toggle"
            aria-expanded={historyOpen}
            onClick={() => {
              setHistoryOpen(!historyOpen);
              setSelected(null);
            }}
          >
            {historyOpen ? "Fechar histórico" : "Alagamentos"}
          </button>
        </div>
      </header>
      <main className="workspace">
        <aside
          className="sidebar"
          hidden={!historyOpen && loadState !== "error"}
        >
          <h2>Histórico de alagamentos</h2>
          <p>
            O catálogo não indica risco atual. Ausência de registros não
            significa ausência de risco.
          </p>
          <section className="section">
            <label className="layer">
              <span>
                <i className="dot historical" />
                Registros históricos
              </span>
              <input
                type="checkbox"
                checked={filters.history}
                onChange={(e) =>
                  setFilters({ ...filters, history: e.target.checked })
                }
              />
            </label>
            <Monitor/><Layers t={territory}/>
            <div className="filter-grid">
              <label>
                Fenômeno
                <select
                  value={filters.phenomenon}
                  onChange={(e) =>
                    setFilters({ ...filters, phenomenon: e.target.value })
                  }
                >
                  <option value="todos">Todos</option>
                  {["alagamento", "inundação", "enxurrada"].map((p) => (
                    <option key={p}>{p}</option>
                  ))}
                </select>
              </label>
              <label>
                Validação
                <select
                  value={filters.validation}
                  onChange={(e) =>
                    setFilters({ ...filters, validation: e.target.value })
                  }
                >
                  <option value="todos">Todas</option>
                  <option value="pendente">Pendente</option>
                  <option value="validado">Validado</option>
                </select>
              </label>
            </div>
          </section>
          <section className="section catalog" id="catalog">
            <h2>
              <span>01</span> Catálogo de evidências{" "}
              <small>{visible.length}</small>
            </h2>
            <div aria-live="polite">
              {loadState === "loading" && <p>Carregando registros…</p>}
              {loadState === "error" && (
                <div className="error-box" role="alert">
                  <p>{loadError} A quantidade de ocorrências é desconhecida.</p>
                  <button onClick={() => setReload((r) => r + 1)}>
                    Recarregar catálogo
                  </button>
                </div>
              )}
              {loadState === "ready" && !visible.length && (
                <p className="empty">
                  Nenhum registro corresponde aos filtros. Isso não indica
                  ausência de risco.
                </p>
              )}
            </div>
            {loadState === "ready" &&
              visible.map((r) => (
                <button
                  className={`record-card ${selected === r.id ? "selected" : ""}`}
                  key={r.id}
                  onClick={() => choose(r.id)}
                  aria-expanded={selected === r.id}
                  aria-controls="record-detail"
                >
                  <span className="card-top">
                    HISTÓRICO · {r.properties.source.documentYear}
                    <span>↗</span>
                  </span>
                  <strong>{r.properties.name}</strong>
                  <span className="card-bottom">
                    {r.geometry
                      ? "Geometria validada"
                      : "Localização a validar"}
                    <span className="mini-dot" />
                  </span>
                </button>
              ))}
          </section>
          <a
            className="source-link"
            href="https://rigeo.sgb.gov.br/items/972a3e98-9e38-4227-85c8-f859354b8919"
            target="_blank"
            rel="noreferrer"
          >
            Consultar carta SGB / IPT de 2015 ↗
          </a>
          <p className="hint">
            Contorno simplificado via Teraserv. Dimensões e fachadas
            ilustrativas. Consulte a Defesa Civil para orientações atuais.
          </p>
        </aside>
        <section className="map-area" aria-label="Exploração geográfica">
          <Suspense
            fallback={
              <div className="map-status">Preparando visualização…</div>
            }
          >
            <OpenMap territory={territory}
              items={loadState === "ready" ? visible : []}
              onSelect={choose}
              reset={reset}
              tilted={tilted}
            />
          </Suspense>
          <div className="map-actions">
            <button onClick={() => setReset((r) => r + 1)}>Recentrar</button>
            <button aria-pressed={tilted} onClick={() => setTilted((t) => !t)}>
              {tilted ? "Vista superior" : "Vista 3D"}
            </button>
          </div>
        </section>
        {current && (
          <section
            className="detail-panel"
            id="record-detail"
            ref={detail}
            tabIndex={-1}
            aria-label="Detalhes da evidência"
          >
            <button
              className="close-detail"
              aria-label="Fechar detalhes"
              onClick={() => {
                setSelected(null);
                (
                  document.querySelector(
                    ".record-card.selected",
                  ) as HTMLButtonElement | null
                )?.focus();
              }}
            >
              ×
            </button>
            <div className="eyebrow">EVIDÊNCIA DOCUMENTAL</div>
            <h2>{current.properties.name}</h2>
            <span className="badge">
              Histórico · {current.properties.source.documentYear}
            </span>
            <p>{current.properties.notes}</p>
            <dl>
              <dt>Fenômeno</dt>
              <dd>{current.properties.phenomenon}</dd>
              <dt>Data do evento</dt>
              <dd>{current.properties.eventDate ?? "Desconhecida"}</dd>
              <dt>Validação</dt>
              <dd>{current.properties.validation}</dd>
              <dt>Precisão</dt>
              <dd>{current.properties.precision}</dd>
              <dt>Instituição</dt>
              <dd>{current.properties.source.institution}</dd>
              <dt>Consulta à fonte</dt>
              <dd>
                {current.properties.source.accessedAt
                  .split("-")
                  .reverse()
                  .join("/")}
              </dd>
              <dt>Licença de reutilização</dt>
              <dd>{current.properties.source.license}</dd>
            </dl>
            <a
              className="primary link-button"
              href={current.properties.source.url}
              target="_blank"
              rel="noreferrer"
            >
              Abrir documento original ↗
            </a>
            <p className="hint">{current.properties.source.title}</p>
          </section>
        )}
      </main>
    </div>
  );
}
