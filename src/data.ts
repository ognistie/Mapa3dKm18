import { z } from 'zod';
import type { Feature, Geometry } from 'geojson';

const position = z.tuple([z.number().min(-180).max(180), z.number().min(-90).max(90)]);
const ring = z.array(position).min(4).refine(p => p[0][0] === p.at(-1)![0] && p[0][1] === p.at(-1)![1], 'Anel não fechado');
const geometry = z.discriminatedUnion('type', [
  z.object({ type: z.literal('Point'), coordinates: position }),
  z.object({ type: z.literal('LineString'), coordinates: z.array(position).min(2) }),
  z.object({ type: z.literal('Polygon'), coordinates: z.array(ring).min(1) }),
]);
const year = z.string().regex(/^\d{4}$/);
const date = z.iso.date();
const source = z.object({ title: z.string().min(1), institution: z.string().min(1), url: z.url().refine(s => s.startsWith('https://'), 'Fonte deve usar HTTPS'), documentYear: year, accessedAt: date, license: z.string().min(1) });
const properties = z.object({
  name: z.string().min(1), phenomenon: z.enum(['alagamento', 'inundação', 'enxurrada']),
  category: z.enum(['histórico', 'suscetibilidade']), validation: z.enum(['pendente', 'validado']),
  precision: z.enum(['sem geometria', 'aproximada', 'validada']), eventDate: date.nullable(),
  notes: z.string().min(1), source,
});
const record = z.object({ type: z.literal('Feature'), id: z.string().min(1), geometry: geometry.nullable(), properties }).superRefine((f, ctx) => {
  if ((f.geometry === null) !== (f.properties.precision === 'sem geometria')) ctx.addIssue({ code: 'custom', message: 'Geometria e precisão incompatíveis' });
  if (f.geometry && f.properties.validation !== 'validado') ctx.addIssue({ code: 'custom', message: 'Geometria só pode ser publicada após validação' });
  if (f.properties.validation === 'validado' && f.properties.source.license === 'não verificada') ctx.addIssue({ code: 'custom', message: 'Validar a licença antes de publicar geometria' });
  if (f.properties.eventDate && f.properties.eventDate > f.properties.source.accessedAt) ctx.addIssue({ code: 'custom', message: 'Evento posterior à consulta' });
});
export const catalogSchema = z.object({ type: z.literal('FeatureCollection'), features: z.array(record) }).superRefine((c, ctx) => {
  const ids = c.features.map(f => f.id);
  if (new Set(ids).size !== ids.length) ctx.addIssue({ code: 'custom', message: 'Identificadores duplicados' });
  for (const f of c.features) if (f.geometry) {
    const pairs = f.geometry.type === 'Point' ? [f.geometry.coordinates] : f.geometry.type === 'LineString' ? f.geometry.coordinates : f.geometry.coordinates.flat();
    if (pairs.some(([lng, lat]) => lng < -46.84 || lng > -46.76 || lat < -23.56 || lat > -23.49)) ctx.addIssue({ code: 'custom', message: `${f.id}: fora da área de revisão do KM 18 e entorno` });
  }
});
export type RecordItem = z.infer<typeof record>;
export type Filters = { phenomenon: string; validation: string; history: boolean; susceptibility: boolean };
export function filterRecords(items: RecordItem[], f: Filters) {
  return items.filter(r => (f.phenomenon === 'todos' || r.properties.phenomenon === f.phenomenon) && (f.validation === 'todos' || r.properties.validation === f.validation) && (r.properties.category === 'histórico' ? f.history : f.susceptibility));
}
export function mapFeatures(items: RecordItem[]): Feature<Geometry>[] {
  return items.filter(r => r.geometry !== null && r.properties.validation === 'validado').map(r => ({ type: 'Feature', id: r.id, geometry: r.geometry!, properties: { id: r.id, category: r.properties.category, name: r.properties.name } }));
}
export async function loadCatalog(signal: AbortSignal) {
  const response = await fetch(`${import.meta.env.BASE_URL}data/records.geojson`, { signal });
  if (!response.ok) throw new Error(`Catálogo indisponível (HTTP ${response.status}).`);
  const parsed = catalogSchema.safeParse(await response.json());
  if (!parsed.success) throw new Error('Catálogo inválido. As ocorrências não foram carregadas.');
  return parsed.data.features;
}
