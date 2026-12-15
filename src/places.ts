import business from './business.json';
import { z } from 'zod';
import { inside } from './neighborhood';
export const categories = [
  'semaforo',
  'placa',
  'onibus',
  'comercio',
  'servico',
  'referencia',
] as const;
export type Category = (typeof categories)[number];
export const categoryLabels: Record<Category, string> = {
  semaforo: 'Semáforos',
  placa: 'Placas',
  onibus: 'Ônibus',
  comercio: 'Comércios',
  servico: 'Serviços',
  referencia: 'Praças e referências',
};
export const categorySymbols: Record<Category, string> = {
  semaforo: '●',
  placa: 'P',
  onibus: 'BUS',
  comercio: '◆',
  servico: 'S',
  referencia: '✦',
};
const safeUrl = z.url().refine((s) => s.startsWith('https://'));
const schema = z.object({
  type: z.literal('Feature'),
  id: z.string().min(1),
  geometry: z.object({
    type: z.literal('Point'),
    coordinates: z
      .tuple([z.number().min(-180).max(180), z.number().min(-90).max(90)])
      .refine(inside, 'Ponto fora do KM 18'),
  }),
  properties: z.object({
    name: z.string().min(1),
    category: z.enum(categories),
    subtype: z.string(),
    address: z.string().nullable(),
    referenceStreet: z.string(),
    streetDistance: z.number().nonnegative(),
    operator: z.string().nullable(),
    hours: z.string().nullable().optional(),
    phone: z.string().nullable().optional(),
    website: safeUrl.nullable(),
    shelter: z.boolean().nullable(),
    bench: z.boolean().nullable(),
    sign: z.string().nullable(),
    geometryPrecision: z.string().min(1),
    source: z.object({
      name: z.enum(['OpenStreetMap', 'Overture Maps']),
      url: safeUrl,
      accessedAt: z.iso.date(),
      updatedAt: z.string().nullable(),
      version: z.number().nullable(),
      license: z.enum(['ODbL-1.0', 'CDLA-Permissive-2.0']),
    }),
    evidence: z.array(
      z.object({ title: z.string(), url: safeUrl, note: z.string() }),
    ),
    limitations: z.string().min(1),
  }),
});
export const placesSchema = z
  .object({ type: z.literal('FeatureCollection'), features: z.array(schema) })
  .refine(
    (c) => new Set(c.features.map((f) => f.id)).size === c.features.length,
    'IDs de locais duplicados',
  );
export type Place = z.infer<typeof schema>;
export async function loadPlaces(signal: AbortSignal) {
  const response = await fetch(
    `${import.meta.env.BASE_URL}data/places.geojson`,
    { signal },
  );
  if (!response.ok)
    throw new Error(`Locais indisponíveis (HTTP ${response.status}).`);
  const data = placesSchema.safeParse(await response.json());
  if (!data.success)
    throw new Error(
      'O catálogo de locais é inválido. Nenhum ponto foi exibido.',
    );
  return placesSchema.parse({
    type: 'FeatureCollection',
    features: [...data.data.features, ...business.features],
  }).features;
}
export function googleMapsLink(place: Place) {
  // A URL created from our independent OSM coordinates, not data imported from Google.
  return `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(`${place.geometry.coordinates[1]},${place.geometry.coordinates[0]}`)}`;
}
