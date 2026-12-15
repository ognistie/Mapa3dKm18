export type StreetDimensions = { width: number; sidewalkWidth: number; curbHeight: number; widthSource: string; pedestrian: boolean };
export function meters(value: unknown): number | null {
  if (typeof value !== 'string' && typeof value !== 'number') return null;
  const text = String(value).trim();
  if (!/^\d+(\.\d+)?\s*(m)?$/.test(text)) return null;
  const number = Number.parseFloat(text);
  return number > 0 && number <= 40 ? number : null;
}
export function streetDimensions(tags: Record<string, unknown>): StreetDimensions {
  // Reprocessing the exported file must not turn an illustrative width into an OSM measurement.
  if (typeof tags.widthSource === 'string' && typeof tags.width === 'number' && typeof tags.sidewalkWidth === 'number' && typeof tags.curbHeight === 'number') {
    return { width: tags.width, sidewalkWidth: tags.sidewalkWidth, curbHeight: tags.curbHeight, widthSource: tags.widthSource, pedestrian: Boolean(tags.pedestrian) };
  }
  const kind = String(tags.highway || tags.kind || 'residential');
  const pedestrian = ['footway', 'path', 'steps', 'pedestrian'].includes(kind);
  const alley = /viela|beco|passagem/i.test(String(tags.name || ''));
  const widths: Record<string, number> = { primary: 11, secondary: 9, tertiary: 8, residential: 6, unclassified: 6, service: 4, living_street: 4, pedestrian: 3, footway: 1.8, path: 1.6, steps: 1.8 };
  const supplied = meters(tags.width);
  const width = supplied ?? (alley ? 2.5 : widths[kind] ?? 6);
  const sidewalkWidth = pedestrian || alley || tags.sidewalk === 'no' ? 0 : meters(tags['sidewalk:both:width']) ?? meters(tags['sidewalk:width']) ?? 1.4;
  return { width, sidewalkWidth, curbHeight: sidewalkWidth ? 0.15 : 0, widthSource: supplied ? 'largura informada no OSM; sem conferência em campo' : 'largura ilustrativa por classe de via', pedestrian: pedestrian || alley };
}
