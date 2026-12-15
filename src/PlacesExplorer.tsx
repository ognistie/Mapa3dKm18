import { useMemo, useState, useRef, useEffect } from 'react';
import {
  categories,
  categoryLabels,
  categorySymbols,
  googleMapsLink,
  type Category,
  type Place,
} from './places';
import { metersBetween, type Position2 } from './navigation';
const normalize = (value: string) =>
  value
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLocaleLowerCase('pt-BR');
type Props = {
  places: Place[];
  error: string;
  loading: boolean;
  sceneReady: boolean;
  selected: Place | null;
  filter: Category | 'todos';
  onFilter: (category: Category | 'todos') => void;
  onSelect: (place: Place | null) => void;
  onVisit: (place: Place) => void;
  onLocate: (place: Place) => void;
  onRetry: () => void;
  onClose: () => void;
  origin: Position2;
};
export default function PlacesExplorer({
  places,
  error,
  loading,
  sceneReady,
  selected,
  filter,
  onFilter,
  onSelect,
  onVisit,
  onLocate,
  onRetry,
  onClose,
  origin,
}: Props) {
  const [query, setQuery] = useState(''),
    [limit, setLimit] = useState(6);
  const panel = useRef<HTMLElement>(null),
    detail = useRef<HTMLElement>(null);
  useEffect(() => {
    if (selected) {
      panel.current?.scrollTo({ top: 0 });
      detail.current?.focus({ preventScroll: true });
    }
  }, [selected]);
  const visible = useMemo(
    () =>
      places
        .filter(
          (p) =>
            (filter === 'todos' || p.properties.category === filter) &&
            normalize(
              `${p.properties.name} ${p.properties.address || ''} ${p.properties.referenceStreet}`,
            ).includes(normalize(query)),
        )
        .sort(
          (a, b) =>
            metersBetween(origin, a.geometry.coordinates) -
            metersBetween(origin, b.geometry.coordinates),
        ),
    [places, filter, query, origin],
  );
  return (
    <aside
      ref={panel}
      className="places-panel"
      aria-label="Locais reais do KM 18"
    >
      <div className="places-title">
        <div>
          <span className="eyebrow">CADASTRO GEOGRÁFICO</span>
          <h2>Descubra o KM 18</h2>
        </div>
        <button aria-label="Fechar locais" onClick={onClose}>
          ×
        </button>
      </div>
      <p className="hint">
        OpenStreetMap e Overture Maps. Precisão em campo e funcionamento atual
        não certificados.
      </p>
      {loading && <p role="status">Carregando locais…</p>}
      {error && (
        <div role="status">
          <p>{error}</p>
          <button onClick={onRetry}>Recarregar locais</button>
        </div>
      )}
      <label className="place-search-label">
        Buscar local
        <input
          aria-label="Buscar locais do bairro"
          type="search"
          value={query}
          onChange={(e) => {
            setQuery(e.target.value);
            setLimit(6);
          }}
          placeholder="Empresa, parada ou rua…"
        />
      </label>
      <label className="place-filter-label">
        Tipo de local
        <select
          aria-label="Tipo de local"
          value={filter}
          onChange={(e) => {
            onFilter(e.target.value as Category | 'todos');
            setLimit(6);
          }}
        >
          <option value="todos">Todos os locais · {places.length}</option>
          {categories.map((c) => (
            <option value={c} key={c}>
              {categoryLabels[c]} ·{' '}
              {places.filter((p) => p.properties.category === c).length}
            </option>
          ))}
        </select>
      </label>
      {selected && (
        <section
          ref={detail}
          tabIndex={-1}
          className="selected-place"
          aria-label="Detalhes do local"
        >
          <button
            className="clear-place"
            aria-label="Fechar detalhe do local"
            onClick={() => onSelect(null)}
          >
            ×
          </button>
          <span className={`place-category ${selected.properties.category}`}>
            {categoryLabels[selected.properties.category]}
          </span>
          <h3>{selected.properties.name}</h3>
          <p>
            {selected.properties.address || 'Endereço completo não cadastrado.'}
          </p>
          <p className="hint">
            Via de referência próxima: {selected.properties.referenceStreet}.{' '}
            {selected.properties.geometryPrecision}.
          </p>
          {selected.properties.operator && (
            <p>Operador / marca: {selected.properties.operator}</p>
          )}
          {selected.properties.category === 'onibus' && (
            <p>
              Abrigo:{' '}
              {selected.properties.shelter === null
                ? 'não informado'
                : selected.properties.shelter
                  ? 'cadastrado'
                  : 'não cadastrado'}{' '}
              · banco:{' '}
              {selected.properties.bench === null
                ? 'não informado'
                : selected.properties.bench
                  ? 'cadastrado'
                  : 'não cadastrado'}
              . Sem horários ou linhas confirmadas.
            </p>
          )}
          {selected.properties.category === 'semaforo' && (
            <p>
              Representação simbólica. Cores e orientação ilustrativas; sem
              estado de operação ao vivo.
            </p>
          )}
          <div className="place-actions">
            <button disabled={!sceneReady} onClick={() => onLocate(selected)}>
              Ver no mapa
            </button>
            <button
              disabled={!sceneReady}
              className="primary"
              onClick={() => onVisit(selected)}
            >
              Explorar ao redor
            </button>
          </div>
          {!sceneReady && (
            <p className="hint" role="status">
              Aguarde o carregamento da cena 3D para navegar até este local.
            </p>
          )}
          <dl>
            <dt>Coordenadas da fonte</dt>
            <dd>
              {selected.geometry.coordinates[1].toFixed(7)},{' '}
              {selected.geometry.coordinates[0].toFixed(7)}
            </dd>
            <dt>Consulta</dt>
            <dd>
              {selected.properties.source.accessedAt
                .split('-')
                .reverse()
                .join('/')}
            </dd>
            <dt>Atualização do registro</dt>
            <dd>
              {selected.properties.source.updatedAt
                ?.slice(0, 10)
                .split('-')
                .reverse()
                .join('/') || 'Não informada na amostra'}
            </dd>
          </dl>
          <div className="place-source-links">
            <a
              href={selected.properties.source.url}
              target="_blank"
              rel="noreferrer"
            >
              {selected.properties.source.name === 'OpenStreetMap'
                ? 'Cadastro original OSM'
                : 'Overture Maps'}{' '}
              ↗
            </a>
            <a href={googleMapsLink(selected)} target="_blank" rel="noreferrer">
              Conferir este ponto no Google Maps ↗
            </a>
            {selected.properties.website && (
              <a
                href={selected.properties.website}
                target="_blank"
                rel="noreferrer"
              >
                Site cadastrado ↗
              </a>
            )}
          </div>
          {selected.properties.evidence.map((e) => (
            <p className="hint" key={e.url}>
              <a href={e.url} target="_blank" rel="noreferrer">
                {e.title} ↗
              </a>
              <br />
              {e.note}
            </p>
          ))}
          <p className="hint">
            {selected.properties.limitations} Modelo 3D ilustrativo, sem
            dimensões ou posição do suporte verificadas.
          </p>
        </section>
      )}
      {!loading && !error && (
        <>
          <p className="places-result" role="status">
            {visible.length} locais encontrados · proximidade da câmera
          </p>
          <ul className="places-list">
            {visible.slice(0, limit).map((place) => (
              <li key={place.id}>
                <button
                  onClick={() => onSelect(place)}
                  aria-pressed={selected?.id === place.id}
                >
                  <span className={`poi-symbol ${place.properties.category}`}>
                    {categorySymbols[place.properties.category]}
                  </span>
                  <span>
                    <strong>{place.properties.name}</strong>
                    <small>
                      {place.properties.address ||
                        place.properties.referenceStreet}
                    </small>
                  </span>
                  <span className="place-distance">
                    {Math.round(
                      metersBetween(origin, place.geometry.coordinates),
                    )}{' '}
                    m
                  </span>
                </button>
              </li>
            ))}
          </ul>
          {visible.length > limit && (
            <button
              className="show-places"
              onClick={() => setLimit((n) => n + 6)}
            >
              Mostrar mais locais
            </button>
          )}
        </>
      )}
    </aside>
  );
}
