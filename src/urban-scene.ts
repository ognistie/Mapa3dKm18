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
    }),
  );
  data[0].features.push(...data[3].features);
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
      plazas: { type: 'geojson', data: parks as FeatureCollection },
      neighborhood: { type: 'geojson', data: BOUNDARY },
      streets: { type: 'geojson', data: data.streets },
      buildings: {
        type: 'geojson',
        data: data.buildings,
        attribution:
          'Google Open Buildings via Overture Maps Foundation · Ruas © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OSM</a> · Edificações <a href="https://github.com/microsoft/GlobalMLBuildingFootprints" target="_blank" rel="noopener">Microsoft / CDLA 2.0</a> + OSM · Recorte Censo 2022 via Teraserv',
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
        paint: { 'fill-color': '#92b6ac' },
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
        paint: { 'fill-color': '#43a275' },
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
