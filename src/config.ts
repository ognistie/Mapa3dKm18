// Referência de câmera, não limite oficial nem posição de ocorrência.
// OSM node 7535653434, consultado via Mapcarta em 04/12/2026.
export const HOME = { lng: -46.80434, lat: -23.52486, zoom: 15, pitch: 0, bearing: 0 };
export const CAMERA_SOURCE = 'https://www.openstreetmap.org/node/7535653434';
export const GOOGLE_KEY = import.meta.env.VITE_GOOGLE_MAPS_API_KEY?.trim() ?? '';
export const TILE_URL = import.meta.env.VITE_RASTER_TILE_URL || 'https://tile.openstreetmap.org/{z}/{x}/{y}.png';
export const TILE_ATTRIBUTION = import.meta.env.VITE_RASTER_ATTRIBUTION || '© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener noreferrer">OpenStreetMap contributors</a>';
