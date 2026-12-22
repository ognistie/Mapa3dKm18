import { referenceSeed, upperFloors } from './baptistone';
import gardens from './gardens.json';
import { geo } from './walk-world';
import parks from './parks.json';
import type { FeatureCollection, LineString } from 'geojson';
import type { StyleSpecification } from 'maplibre-gl';
import { BOUNDARY } from './neighborhood';
export type SceneData = {
  buildings: FeatureCollection;
  streets: FeatureCollection<LineString>;
  surfaces: FeatureCollection;
  details: FeatureCollection;
};
export async function loadScene(signal: AbortSignal): Promise<SceneData> {
  const names = [
    'scene-buildings',
    'streets',
    'urban-surfaces',
    'infill',
    'plan',
  ];
  const data = await Promise.all(
    names.map(async (name) => {
      const response = await fetch(
        `${import.meta.env.BASE_URL}data/${name}.geojson`,
        { signal },
      );
      if (!response.ok)
        throw new Error(
          `Dados 3D indisponíveis (${name}, HTTP ${response.status}).`,
        );
      const json = await response.json();
      if (
        json.type !== 'FeatureCollection' ||
        !Array.isArray(json.features) ||
        !json.features.length
      )
        throw new Error(`Arquivo ${name} inválido ou vazio.`);
      return json;
    }).map((request, i) => request.catch((error) => {
      if (names[i] !== 'plan' || signal.aborted) throw error;
      console.warn('Planta indisponível. Usando as edificações anteriores.', error);
      return { features: [] };
    })),
  );
  data[0].features.push(...data[3].features, ...data[4].features);
  // Stable appearance by footprint, shared by the map and pedestrian world.
  const walls = ['#d4c7b4','#9eaba6','#c7b5a3','#e8dfce','#b2bcc1','#b89c83','#b1ae99','#cfad91','#d7d3c9','#98aab3','#beb7a9'];
  const roofs = ['#a46046','#9d9488','#8d7c71','#b57958','#aaada9','#834f41','#c2bdb1'];
  for (const feature of data[0].features) {
    const hash = Array.from(JSON.stringify(feature.geometry.coordinates)).reduce(
      (h,c) => Math.imul(h ^ c.charCodeAt(0), 16777619) >>> 0, 2166136261);
    Object.assign(feature.properties,{visualSeed:hash, color:walls[hash%walls.length],
      roofColor:roofs[(hash>>>8)%roofs.length]});
  }
  return {
    buildings: data[0],
    streets: data[1],
    surfaces: data[2],
    details: {type:'FeatureCollection',features:[]},
  };
}
export function sceneStyle(data: SceneData): StyleSpecification {
  return {
    version: 8,
    light: {
      anchor: 'map',
      color: '#fff3df',
      intensity: 0.45,
      position: [1.5, 150, 45],
    },
    sky: {
      'sky-color': '#b5cedc',
      'horizon-color': '#edf0e8',
      'fog-color': '#d8e2da',
      'sky-horizon-blend': 0.65,
      'horizon-fog-blend': 0.6,
      'fog-ground-blend': 0.15,
    },
    sources: {
      gardens: { type:'geojson', data:{type:'FeatureCollection',features:gardens.map(([x,z,s],i)=>({
        type:'Feature' as const, geometry:{type:'Point' as const, coordinates:geo({x,z})},
        properties:{s, tint:['#496944','#5a7945','#69864d','#486a54'][i%4]}
      }))}},
      plazas: { type: 'geojson', data: parks as FeatureCollection },
      neighborhood: { type: 'geojson', data: BOUNDARY },
      streets: { type: 'geojson', data: data.streets },
      buildings: {
        type: 'geojson',
        data: data.buildings.features.some(f=>f.properties?.visualSeed===referenceSeed)
          ? {...data.buildings,features:[...data.buildings.features,upperFloors()]}
          : data.buildings,
        attribution:
          'Google Open Buildings via Overture Maps Foundation · Ruas © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OSM</a> · Edificações <a href="https://github.com/microsoft/GlobalMLBuildingFootprints" target="_blank" rel="noopener">Microsoft / CDLA 2.0</a> + OSM + km18.pdf · Alturas Google Open Buildings 2.5D / CC BY 4.0 · Recorte Censo 2022 via Teraserv',
      },
      surfaces: { type: 'geojson', data: data.surfaces },
      details: { type: 'geojson', data: data.details },
      visitor: {
        type: 'geojson',
        data: { type: 'FeatureCollection', features: [] },
      },
    },
    layers: [
      {
        id: 'background',
        type: 'background',
        paint: { 'background-color': '#142f42' },
      },
      {
        id: 'land',
        type: 'fill',
        source: 'neighborhood',
        paint: { 'fill-color': '#b2ad94' },
      },
      {
        id: 'boundary',
        type: 'line',
        source: 'neighborhood',
        paint: {
          'line-color': '#90f7d2',
          'line-width': 1.5,
          'line-dasharray': [3, 2],
        },
      },
      {
        id: 'park-ground',
        type: 'fill',
        source: 'plazas',
        paint: { 'fill-color': '#829563' },
      },
      {
        id: 'pavement',
        type: 'fill',
        source: 'surfaces',
        filter: ['!=', ['get', 'type'], 'sidewalk'],
        paint: {
          'fill-color': [
            'case',
            ['==', ['get', 'type'], 'alley'],
            '#9b9990',
            '#53595a',
          ],
        },
      },
      {
        id: 'sidewalks',
        type: 'fill-extrusion',
        source: 'surfaces',
        filter: ['==', ['get', 'type'], 'sidewalk'],
        paint: {
          'fill-extrusion-color': '#d5cdbc',
          'fill-extrusion-height': ['get', 'top'],
          'fill-extrusion-base': 0,
          'fill-extrusion-opacity': 1,
        },
      },
      {
        id: 'markings',
        type: 'fill',
        source: 'details',
        minzoom: 17,
        filter: ['==', ['get', 'type'], 'marking'],
        paint: { 'fill-color': ['get', 'color'] },
      },
      {
        id:'shade', type:'fill', source:'buildings',
        paint:{'fill-color':'#302e2c','fill-opacity':0.32,'fill-translate':[3,4],'fill-translate-anchor':'map'},
      },
      {
        id: 'buildings',
        type: 'fill-extrusion',
        source: 'buildings',
        paint: {
          'fill-extrusion-color': ['coalesce', ['get', 'color'], '#d0c6b8'],
          'fill-extrusion-height': ['get', 'height'],
          'fill-extrusion-base': 0,
          'fill-extrusion-opacity': 1,
          'fill-extrusion-vertical-gradient': true,
        },
      },
      {
        id: 'roofs',
        type: 'fill-extrusion',
        source: 'buildings',
        minzoom: 14,
        paint: {
          'fill-extrusion-color': ['coalesce', ['get', 'roofColor'], '#a18f80'],
          'fill-extrusion-base': ['get', 'height'],
          'fill-extrusion-height': ['+', ['get', 'height'], 0.18],
          'fill-extrusion-opacity': 1,
        },
      },
      {
        id: 'facades',
        type: 'fill-extrusion',
        source: 'details',
        minzoom: 18,
        filter: ['in', ['get', 'type'], ['literal', ['window', 'door']]],
        paint: {
          'fill-extrusion-color': ['get', 'color'],
          'fill-extrusion-base': ['get', 'base'],
          'fill-extrusion-height': ['get', 'top'],
          'fill-extrusion-opacity': 1,
          'fill-extrusion-vertical-gradient': false,
        },
      },
      {
        id:'canopies', type:'circle',source:'gardens',
        paint:{'circle-color':['get','tint'],'circle-radius':['interpolate',['exponential',2],['zoom'],14,1.5,19,['*',14,['get','s']]],
          'circle-blur':0.22,'circle-opacity':0.91,'circle-pitch-alignment':'map','circle-pitch-scale':'map'},
      },
      {
        id: 'visitor',
        type: 'circle',
        source: 'visitor',
        paint: {
          'circle-color': '#dbaf50',
          'circle-radius': 5,
          'circle-stroke-width': 2,
          'circle-stroke-color': '#fff',
        },
      },
    ],
  };
}
