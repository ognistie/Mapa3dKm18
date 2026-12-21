import { section } from './baptistone'
import { geo } from './walk-world'
import {useOverlay,type Territory} from './Territory'
import type { Save } from './Explore';
import type { SceneData } from './urban-scene';
import { lazy, Suspense, useEffect, useRef, useState } from 'react';
import type { Map as LibreMap, GeoJSONSource, Marker } from 'maplibre-gl';
import type { FeatureCollection, LineString } from 'geojson';
import { point, featureCollection, along, length } from '@turf/turf';
import { mapFeatures, type RecordItem } from './data';
import {
  EXTENT,
  CENTER,
  buildStreetGraph,
  initialWalker,
  inside,
  type StreetGraph,
} from './neighborhood';
import { headingBetween, type Position2 } from './navigation';
import { loadScene, sceneStyle } from './urban-scene';

import PlacesExplorer from './PlacesExplorer';
import {
  loadPlaces,
  categorySymbols,
  type Place,
  type Category,
} from './places';
import { streetFurniture } from './street-furniture';
import 'maplibre-gl/dist/maplibre-gl.css';
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url';

const Explore = lazy(() => import('./Explore'));
type Props = { territory:Territory;
  items: RecordItem[];
  onSelect: (id: string) => void;
  reset: number;
  tilted: boolean;
};
const emptyRoads: FeatureCollection<LineString> = {
  type: 'FeatureCollection',
  features: [],
};
export default function OpenMap({ territory,items, onSelect, reset, tilted }: Props) {
  const sceneData = useRef<SceneData | null>(null);
  const [tour, setTour] = useState(false),
    [save, setSave] = useState<Save>();
  function exitTour(s: Save) {
    setSave(s);
    setTour(false);
    overview();
    const m = map.current;
    if (!m) return;
    m.jumpTo({
      center: s.position,
      zoom: 17,
      bearing: 0,
      pitch: tilt.current ? 45 : 0,
    });
    (m.getSource('visitor') as GeoJSONSource | undefined)?.setData(
      featureCollection([point(s.position)]),
    );
    const data = featureCollection(
      s.trip && s.trip.path.length > 1
        ? [
            {
              type: 'Feature' as const,
              properties: {},
              geometry: {
                type: 'LineString' as const,
                coordinates: s.trip.path,
              },
            },
          ]
        : [],
    );
    if (!m.getSource('tour-route')) {
      m.addSource('tour-route', { type: 'geojson', data });
      m.addLayer({
        id: 'tour-route',
        type: 'line',
        source: 'tour-route',
        paint: { 'line-width': 4, 'line-color': '#008577' },
      });
    } else (m.getSource('tour-route') as GeoJSONSource).setData(data);
  }
  const container = useRef<HTMLDivElement>(null),
    map = useRef<LibreMap | null>(null);
  const graph = useRef<StreetGraph>(new Map()),
    roads = useRef(emptyRoads);
  const tilt = useRef(tilted);
  tilt.current = tilted;
  const select = useRef(onSelect);
  select.current = onSelect;
  const latest = useRef(items);
  latest.current = items;
  const [ready, setReady] = useState(false),
    [attempt, setAttempt] = useState(0);
  const [status, setStatus] = useState('Carregando o bairro 3D…'),
    [error, setError] = useState(false);
  const [building, setBuilding] = useState<Record<string, string> | null>(null);
  const [streetOptions, setStreetOptions] = useState<string[]>([]),
    [chosenStreet, setChosenStreet] = useState('');
  const [places, setPlaces] = useState<Place[]>([]),
    [placesLoading, setPlacesLoading] = useState(true),
    [placesError, setPlacesError] = useState(''),
    [placesReload, setPlacesReload] = useState(0);
  const [placesOpen, setPlacesOpen] = useState(false),
    [selectedPlace, setSelectedPlace] = useState<Place | null>(null),
    [placeFilter, setPlaceFilter] = useState<Category | 'todos'>('todos');
  function overview() {
    setBuilding(null);
    map.current?.fitBounds(
      [
        [EXTENT[0], EXTENT[1]],
        [EXTENT[2], EXTENT[3]],
      ],
      {
        padding: { top: 75, left: 22, right: 22, bottom: 130 },
        pitch: tilt.current ? 40 : 0,
        bearing: -9,
        duration: 0,
      },
    );
  }
  const picked = useRef<Place['id'] | undefined>(undefined);
  function enter(
    p?: Position2,
    preferredStreet?: string,
    target?: Position2,
    placeId?: Place['id'],
  ) {
    if (p) {
      const walker = initialWalker(graph.current, p, preferredStreet);
      if (!walker) return;
      const node = graph.current.get(walker.node)!;
      setSave({
        position: node.position,
        placeId,
        yaw:
          ((target ? headingBetween(node.position, target) : walker.heading) *
            Math.PI) /
          180,
      });
    }
    setBuilding(null);
    setPlacesOpen(false);
    setTour(true);
    setChosenStreet('');
  }
  function choosePlace(place: Place | null) {
    picked.current = place?.id;
    setSelectedPlace(place);
    setBuilding(null);
    if (place) setPlacesOpen(true);
  }
  function visitPlace(place: Place) {
    if (!ready || !map.current) return;
    enter(
      place.geometry.coordinates,
      place.properties.referenceStreet,
      place.geometry.coordinates,
      place.id,
    );
  }
  function locatePlace(place: Place) {
    if (!ready || !map.current) return;
    overview();
    map.current?.easeTo({
      center: place.geometry.coordinates,
      zoom: 19,
      pitch: 55,
      bearing: 0,
      duration: matchMedia('(prefers-reduced-motion: reduce)').matches
        ? 0
        : 450,
    });
  }
  useEffect(() => {
    const controller = new AbortController();
    setPlacesLoading(true);
    setPlacesError('');
    const timer = window.setTimeout(() => {
      controller.abort();
      setPlacesLoading(false);
      setPlacesError('A consulta de locais demorou demais. Tente novamente.');
    }, 12000);
    loadPlaces(controller.signal)
      .then((data) => {
        if (!controller.signal.aborted) setPlaces(data);
      })
      .catch((e) => {
        if (!controller.signal.aborted) {
          setPlaces([]);
          setPlacesError(
            e instanceof Error ? e.message : 'Falha ao carregar locais.',
          );
        }
      })
      .finally(() => {
        clearTimeout(timer);
        if (!controller.signal.aborted) setPlacesLoading(false);
      });
    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [placesReload]);
  useEffect(() => {
    const m = map.current;
    if (!m || !ready) return;
    const data = streetFurniture(places);
    if (m.getSource('street-fixtures'))
      (m.getSource('street-fixtures') as GeoJSONSource).setData(data);
    else {
      m.addSource('street-fixtures', { type: 'geojson', data });
      m.addLayer({
        id: 'street-fixtures',
        type: 'fill-extrusion',
        source: 'street-fixtures',
        minzoom: 17,
        paint: {
          'fill-extrusion-color': ['get', 'color'],
          'fill-extrusion-base': ['get', 'base'],
          'fill-extrusion-height': ['get', 'top'],
          'fill-extrusion-opacity': 1,
        },
      });
    }
    m.setFilter(
      'street-fixtures',
      placeFilter === 'todos' ? null : ['==', ['get', 'category'], placeFilter],
    );
  }, [places, ready, placeFilter]);
  useEffect(() => {
    const m = map.current;
    if (!m || !ready) return;
    let disposed = false;
    const markers: {
      marker: Marker;
      element: HTMLButtonElement;
      place: Place;
    }[] = [];
    function update() {
      const zoom = m!.getZoom();
      const occupied: { x: number; y: number }[] = [];
      const focus = markers.find((m) => m.place.id === picked.current);
      for (const { element, place } of focus
        ? [focus, ...markers.filter((m) => m !== focus)]
        : markers) {
        const p = m!.project(place.geometry.coordinates);
        const show = zoom >= 17;
        const hidden =
          (zoom < 16 &&
            ['semaforo', 'placa'].includes(place.properties.category)) ||
          occupied.some(
            (o) =>
              Math.abs(p.x - o.x) < (show ? 124 : zoom >= 16 ? 30 : 60) &&
              Math.abs(p.y - o.y) < (show ? 37 : zoom >= 16 ? 29 : 55),
          );
        element.style.visibility = hidden ? 'hidden' : 'visible';
        element.classList.toggle('show-place-name', show);
        if (!hidden) occupied.push(p);
      }
    }
    import('maplibre-gl').then(({ Marker }) => {
      if (disposed) return;
      for (const place of places.filter(
        (p) => placeFilter === 'todos' || p.properties.category === placeFilter,
      )) {
        const button = document.createElement('button');
        button.className = `poi-marker ${place.properties.category}`;
        button.setAttribute('aria-label', `Consultar ${place.properties.name}`);
        button.title = place.properties.name;
        const icon = document.createElement('span');
        icon.className = 'poi-marker-icon';
        icon.textContent =
          place.properties.subtype === 'park'
            ? '♣'
            : /restaurant|bar|eatery/.test(place.properties.subtype)
              ? '☕'
              : categorySymbols[place.properties.category];
        const label = document.createElement('span');
        label.className = 'poi-marker-name';
        label.textContent = place.properties.name;
        button.append(icon, label);
        button.addEventListener('click', (e) => {
          e.stopPropagation();
          choosePlace(place);
        });
        const marker = new Marker({
          element: button,
          anchor: 'bottom',
          offset: [0, -20],
        })
          .setLngLat(place.geometry.coordinates)
          .addTo(m!);
        markers.push({ marker, element: button, place });
      }
      const priority = (p: Place) =>
        p.properties.category === 'referencia'
          ? 0
          : p.properties.category === 'onibus'
            ? 1
            : p.properties.source.name === 'Overture Maps'
              ? 3
              : 2;
      markers.sort((a, b) => priority(a.place) - priority(b.place));
      update();
      m!.on('move', update);
    });
    return () => {
      disposed = true;
      m.off('move', update);
      for (const item of markers) item.marker.remove();
    };
  }, [places, ready, placeFilter]);

  useEffect(() => {
    let disposed = false;
    const controller = new AbortController();
    setReady(false);
    setStatus('Carregando o bairro 3D…');
    setError(false);
    const timer = window.setTimeout(() => {
      if (!disposed) {
        setStatus('Carregamento demorado. Verifique o servidor local.');
        setError(true);
      }
    }, 30000);
    Promise.all([import('maplibre-gl'), loadScene(controller.signal)])
      .then(([lib, scene]) => {
        if (disposed || !container.current) return;
        const { Map, NavigationControl, setWorkerUrl } = lib;
        setWorkerUrl(workerUrl);
        sceneData.current = scene;
        roads.current = scene.streets;
        graph.current = buildStreetGraph(scene.streets);
        setStreetOptions(
          [
            ...new Set(
              scene.streets.features.map((f) => f.properties?.name as string),
            ),
          ].sort((a, b) => a.localeCompare(b, 'pt-BR')),
        );
        const m = new Map({
          container: container.current,
          canvasContextAttributes: { antialias: true },
          center: CENTER,
          zoom: 15.8,
          pitch: tilt.current ? 55 : 0,
          bearing: -20,
          maxPitch: 85,
          minZoom: 13,
          maxZoom: 24,
          maxBounds: [
            [EXTENT[0] - 0.005, EXTENT[1] - 0.021],
            [EXTENT[2] + 0.005, EXTENT[3] + 0.021],
          ],
          attributionControl: { compact: false },
          locale: {
            'Map.Title': 'Maquete 3D do KM 18',
            'NavigationControl.ZoomIn': 'Aproximar',
            'NavigationControl.ZoomOut': 'Afastar',
            'NavigationControl.ResetBearing': 'Orientar ao norte',
          },
          style: sceneStyle(scene),
        });
        map.current = m;
        m.addControl(new NavigationControl(), 'top-right');
        m.on('error', () => {
          if (!disposed) {
            clearTimeout(timer);
            setError(true);
            setStatus(
              'Falha ao carregar a cena 3D. O catálogo continua disponível.',
            );
          }
        });
        m.on('load', () => {
          if (disposed) return;
          clearTimeout(timer);
          setStatus('');
          setError(false);
          let loadingDetails=false
          const loadDetails=async()=>{
            if(m.getZoom()<16.8||loadingDetails)return
            loadingDetails=true
            try{
             const response=await fetch(import.meta.env.BASE_URL+'data/urban-details.geojson',{signal:controller.signal})
             if(!response.ok)throw Error('Detalhes da maquete indisponíveis')
             const details=await response.json()
             if(!disposed)(m.getSource('details') as GeoJSONSource)?.setData(details)
            }catch(err){loadingDetails=false;if(!disposed)console.warn(err)}
          }
          m.on('zoomend',loadDetails);void loadDetails()
          setReady(true);
          overview();
          m.addSource('records', {
            type: 'geojson',
            data: {
              type: 'FeatureCollection',
              features: mapFeatures(latest.current).filter(
                (f) =>
                  f.geometry.type !== 'Point' || inside(f.geometry.coordinates),
              ),
            },
          });
          m.addLayer({
            id: 'areas',
            type: 'fill',
            source: 'records',
            filter: ['==', '$type', 'Polygon'],
            paint: { 'fill-color': '#277fbb', 'fill-opacity': 0.25 },
          });
          m.addLayer({
            id: 'segments',
            type: 'line',
            source: 'records',
            filter: ['==', '$type', 'LineString'],
            paint: { 'line-color': '#b46d28', 'line-width': 5 },
          });
          m.addLayer({
            id: 'points',
            type: 'circle',
            source: 'records',
            filter: ['==', '$type', 'Point'],
            paint: { 'circle-radius': 8, 'circle-color': '#b46d28' },
          });
          for (const layer of ['areas', 'segments', 'points'])
            m.on('click', layer, (e) => {
              const id = e.features?.[0]?.properties?.id;
              if (id) select.current(id);
            });
          for (const layer of ['buildings', 'roofs'])
            m.on('click', layer, (e) => {
              const f = e.features?.[0];
              if (f) {
                setBuilding(f.properties as Record<string, string>);
                choosePlace(null);
                setPlacesOpen(false);
              }
            });
          m.on('click', 'pavement', (e) => {
            enter(
              [e.lngLat.lng, e.lngLat.lat],
              e.features?.[0]?.properties?.name,
            );
          });
          for (const layer of ['buildings', 'pavement']) {
            m.on('mouseenter', layer, () => {
              m.getCanvas().style.cursor = 'pointer';
            });
            m.on('mouseleave', layer, () => {
              m.getCanvas().style.cursor = '';
            });
          }
        });
      })
      .catch((e) => {
        if (!disposed && !controller.signal.aborted) {
          clearTimeout(timer);
          setError(true);
          setStatus(
            e instanceof Error
              ? e.message
              : 'Não foi possível iniciar o mapa. Verifique o suporte a WebGL.',
          );
        }
      });
    return () => {
      disposed = true;
      controller.abort();
      clearTimeout(timer);
      map.current?.remove();
      map.current = null;
    };
  }, [attempt]);
  useEffect(() => {
    (map.current?.getSource('records') as GeoJSONSource | undefined)?.setData({
      type: 'FeatureCollection',
      features: mapFeatures(items).filter(
        (f) => f.geometry.type !== 'Point' || inside(f.geometry.coordinates),
      ),
    });
  }, [items]);
  useEffect(() => {
    if (map.current) overview();
  }, [reset]);
  useEffect(() => {
    map.current?.jumpTo({ pitch: tilted ? 55 : 0 });
  }, [tilted]);
  const opened=useRef(false)
  useEffect(()=>{
   if(!ready||opened.current||placesLoading)return
   opened.current=true
   const p=location.hash.slice(3).split(',').map(Number)
   if(location.hash.startsWith('#p=')&&p.length===2&&p.every(Number.isFinite)&&inside(p))enter([p[0],p[1]])
  },[ready,placesLoading])
  useOverlay(map.current,ready,territory)
  return (
    <>
      {tour && sceneData.current && (
        <Suspense fallback={<div className="map-status">Abrindo passeio…</div>}>
          <Explore territory={territory}
            data={sceneData.current}
            graph={graph.current}
            places={places}
            initial={save}
            exit={exitTour}
          />
        </Suspense>
      )}
      <div
        className="map-canvas"
        ref={container}
        tabIndex={0}
        aria-label="Mapa do KM 18"
      />
      {status && (
        <div className={`map-status ${error ? 'is-error' : ''}`} role="status">
          {status}
          {error && (
            <button onClick={() => setAttempt((a) => a + 1)}>
              Tentar novamente
            </button>
          )}
        </div>
      )}
      <button
        className="places-toggle"
        aria-expanded={placesOpen}
        onClick={() => {
          setPlacesOpen((v) => !v);
          setBuilding(null);
        }}
      >
        ⌕ Locais reais{' '}
        {placesLoading ? '…' : placesError ? '!' : `· ${places.length}`}
      </button>
      {placesOpen && (
        <PlacesExplorer
          places={places}
          error={placesError}
          loading={placesLoading}
          sceneReady={ready}
          selected={selectedPlace}
          filter={placeFilter}
          onFilter={setPlaceFilter}
          onSelect={choosePlace}
          onVisit={visitPlace}
          onLocate={locatePlace}
          onRetry={() => setPlacesReload((r) => r + 1)}
          onClose={() => setPlacesOpen(false)}
          origin={save?.position ?? CENTER}
        />
      )}
      {ready && (
        <div className="launch">
          <label>
            <span>DESTINO</span>
            <select
              aria-label="Escolher rua do KM 18"
              value={chosenStreet}
              onChange={(e) => {
                setChosenStreet(e.target.value);
                // Boundary clipping can leave a tiny stub before the real street.
                const f = roads.current.features
                  .filter(f => f.properties?.name === e.target.value)
                  .sort((a,b) => length(b) - length(a))[0];
                if (f)
                  enter(
                    along(f, length(f) / 2).geometry.coordinates as Position2,
                    e.target.value,
                  );
              }}
            >
              <option value="">Escolha uma rua</option>
              {streetOptions.map((name) => (
                <option key={name}>{name}</option>
              ))}
            </select>
          </label>
          <button className="pilot-link" onClick={() => enter(geo(section), 'Rua Alexandre Baptistone')}>
            <small>Trecho piloto</small>Rua Alexandre Baptistone
          </button>
          <button onClick={() => enter()}>
            {save ? 'Retomar passeio' : 'Passeio em terceira pessoa'}
          </button>
        </div>
      )}
      {building && (
        <aside className="building-info" aria-label="Edificação selecionada">
          <button
            aria-label="Fechar edificação"
            onClick={() => setBuilding(null)}
          >
            ×
          </button>
          <strong>{building.name}</strong>
          <p>{building.source}</p>
          <p>
            {building.height} m · {building.heightSource}
          </p>
          <p className="hint">
            Fachada decorativa, sem levantamento. {building.renderAdjustment}
          </p>
          {building.sourceUrl && <a href={building.sourceUrl} target="_blank" rel="noreferrer">
            Consultar origem ↗
          </a>}
        </aside>
      )}
    </>
  );
}
