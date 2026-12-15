import { describe, expect, it } from 'vitest';
import { catalogSchema, filterRecords, mapFeatures } from '../src/data';
import { readFileSync } from 'node:fs';
const input = () => JSON.parse(readFileSync('public/data/records.geojson', 'utf8'));
const all = { phenomenon: 'todos', validation: 'todos', history: true, susceptibility: true };
describe('catálogo de evidências', () => {
  it('preserva data desconhecida e não inventa posição para fonte histórica', () => {
    const { features } = catalogSchema.parse(input());
    expect(features[0].properties.eventDate).toBeNull();
    expect(mapFeatures(features)).toEqual([]);
  });
  it('filtra por fenômeno, validação e camada', () => {
    const { features } = catalogSchema.parse(input());
    expect(filterRecords(features, all)).toHaveLength(1);
    expect(filterRecords(features, { ...all, phenomenon: 'enxurrada' })).toHaveLength(0);
    expect(filterRecords(features, { ...all, validation: 'validado' })).toHaveLength(0);
    expect(filterRecords(features, { ...all, history: false })).toHaveLength(0);
  });
  it('rejeita IDs duplicados e origem insegura', () => {
    const c = input(); c.features.push(structuredClone(c.features[0]));
    expect(catalogSchema.safeParse(c).success).toBe(false);
    const d = input(); d.features[0].properties.source.url = 'javascript:alert(1)';
    expect(catalogSchema.safeParse(d).success).toBe(false);
  });
  it('não publica geometria pendente ou sem revisão da licença', () => {
    const c = input(); c.features[0].geometry = { type: 'Point', coordinates: [-46.8, -23.53] }; c.features[0].properties.precision = 'aproximada';
    expect(catalogSchema.safeParse(c).success).toBe(false);
    c.features[0].properties.validation = 'validado';
    expect(catalogSchema.safeParse(c).success).toBe(false);
    c.features[0].properties.source.license = 'Fixture de teste; não é uma ocorrência real';
    expect(mapFeatures(catalogSchema.parse(c).features)).toHaveLength(1);
  });
  it('rejeita coordenadas invertidas e fora do entorno', () => {
    const c = input(); const f = c.features[0];
    f.geometry = { type: 'Point', coordinates: [-23.53, -46.8] }; f.properties.precision = 'aproximada'; f.properties.validation = 'validado'; f.properties.source.license = 'Fixture de teste';
    expect(catalogSchema.safeParse(c).success).toBe(false);
  });
  it('rejeita anel aberto e evento posterior à consulta', () => {
    const c = input(); c.features[0].geometry = { type: 'Polygon', coordinates: [[[-46.8,-23.53],[-46.79,-23.53],[-46.79,-23.52],[-46.81,-23.52]]] };
    expect(catalogSchema.safeParse(c).success).toBe(false);
    const d = input(); d.features[0].properties.eventDate = '2027-01-01';
    expect(catalogSchema.safeParse(d).success).toBe(false);
  });
});
