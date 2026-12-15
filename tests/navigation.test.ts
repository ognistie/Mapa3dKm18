import { expect, it, describe } from 'vitest';
import { readFileSync } from 'node:fs';
import { buildStreetGraph, initialWalker, inside } from '../src/neighborhood';
import { along, length, area, intersect, featureCollection } from '@turf/turf';
import type { FeatureCollection, LineString, Polygon, MultiPolygon } from 'geojson';
import { advanceCursor, cursorPosition, metersBetween, type Cursor } from '../src/navigation';
import { streetDimensions } from '../src/street-dimensions';
const graph = buildStreetGraph(JSON.parse(readFileSync('public/data/streets.geojson', 'utf8')));
const start = initialWalker(graph)!;
const initial = (): Cursor => ({ from: start.node, to: null, offset: 0, direction: 1, heading: start.heading, blocked: false });
describe('movimento contínuo', () => {
  it('interpola dentro da aresta, sem pular para um nó', () => {
    const cursor = advanceCursor(graph, initial(), 0.35);
    expect(cursor.to).not.toBeNull(); expect(cursor.offset).toBeCloseTo(0.35);
    expect(metersBetween(cursorPosition(graph, initial()), cursorPosition(graph, cursor))).toBeCloseTo(0.35, 3);
  });
  it('retorna pelo mesmo caminho ao inverter antes do cruzamento', () => {
    const forward = advanceCursor(graph, initial(), 1);
    const back = advanceCursor(graph, forward, -1);
    expect(metersBetween(cursorPosition(graph, initial()), cursorPosition(graph, back))).toBeLessThan(0.001);
  });
  it('distância independe da quantidade de frames e permanece no bairro', () => {
    const once = advanceCursor(graph, initial(), 7);
    let frames = initial(); for (let i = 0; i < 140; i++) { frames = advanceCursor(graph, frames, 0.05); expect(inside(cursorPosition(graph, frames))).toBe(true); }
    expect(metersBetween(cursorPosition(graph, once), cursorPosition(graph, frames))).toBeLessThan(0.001);
  });
  it('para no fim de uma via sem saltar para outra', () => {
    const endGraph = new Map([['only', { id: 'only', position: [-46.8, -23.53] as [number, number], name: 'fim', neighbors: new Set<string>() }]]);
    const cursor = advanceCursor(endGraph, { ...initial(), from: 'only' }, 2);
    expect(cursor.blocked).toBe(true); expect(cursor.from).toBe('only');
  });
  it('seleciona a viela sem assumir o nome da rua do cruzamento', () => {
    const roads = JSON.parse(readFileSync('public/data/streets.geojson', 'utf8')) as FeatureCollection<LineString>;
    const alley = roads.features.find(f => f.properties?.name === 'Viela Treze de Maio')!;
    const p = along(alley, length(alley) / 2).geometry.coordinates;
    const initial = initialWalker(graph, p, 'Viela Treze de Maio')!;
    expect(graph.get(initial.node)!.name).toBe('Viela Treze de Maio');
  });
});
describe('dimensões explícitas ou ilustrativas', () => {
  it('diferencia vielas, vias locais e avenidas', () => {
    const alley = streetDimensions({name:'Viela Treze de Maio', highway:'residential'});
    expect(alley.width).toBe(2.5); expect(alley.sidewalkWidth).toBe(0);
    expect(streetDimensions({highway:'residential'}).width).toBe(6);
    expect(streetDimensions({highway:'primary'}).width).toBe(11);
  });
  it('preserva largura OSM e não interpreta unidades desconhecidas como metros', () => {
    expect(streetDimensions({highway:'residential',width:'4.5 m'}).width).toBe(4.5);
    expect(streetDimensions({highway:'residential',width:'20 ft'}).widthSource).toContain('ilustrativa');
    expect(streetDimensions({highway:'footway'}).curbHeight).toBe(0);
    expect(streetDimensions({highway:'residential',sidewalk:'no'}).sidewalkWidth).toBe(0);
  });
  it('não transforma dimensão ilustrativa em medida ao reprocessar os dados', () => {
    const original = streetDimensions({ highway: 'residential', sidewalk: 'no' });
    expect(streetDimensions({ ...original, kind: 'residential' })).toEqual(original);
  });
  it('não levanta calçada sobre o pavimento nos cruzamentos', { timeout: 15000 }, () => {
    const data = JSON.parse(readFileSync('public/data/urban-surfaces.geojson', 'utf8')) as FeatureCollection<Polygon | MultiPolygon>;
    const sidewalk = data.features.find(f => f.properties?.type === 'sidewalk')!;
    expect(sidewalk.properties?.top).toBe(0.15);
    for (const f of data.features.filter(f => f.properties?.type === 'road').filter((_, i) => i % 8 === 0)) {
      const overlap = intersect(featureCollection([sidewalk, f]));
      expect(overlap ? area(overlap) : 0).toBeLessThan(0.001);
    }
  });
});
