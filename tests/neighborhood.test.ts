import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { difference, featureCollection, area } from '@turf/turf';
import { BOUNDARY, buildStreetGraph, initialWalker, walkStep, inside, cameraTarget } from '../src/neighborhood';
import type { FeatureCollection, LineString, Polygon, MultiPolygon } from 'geojson';
const roads = JSON.parse(readFileSync('public/data/streets.geojson', 'utf8')) as FeatureCollection<LineString>;
const buildings = JSON.parse(readFileSync('public/data/buildings.geojson', 'utf8')) as FeatureCollection<Polygon | MultiPolygon>;
describe('KM 18 recortado e navegação virtual', () => {
  const graph = buildStreetGraph(roads);
  it('não possui área construída fora do contorno', { timeout: 30000 }, () => {
    expect(buildings.features.length).toBeGreaterThan(1000);
    const infill = JSON.parse(readFileSync('public/data/infill.geojson', 'utf8')) as FeatureCollection<Polygon>;
    expect(infill.features).toHaveLength(130);
    for (const f of [...buildings.features, ...infill.features]) {
      const outside = difference(featureCollection([f, BOUNDARY]));
      expect(outside ? area(outside) : 0).toBeLessThan(0.01);
    }
  });
  it('todos os pontos de navegação permanecem no bairro', () => {
    expect(graph.size).toBeGreaterThan(500);
    for (const node of graph.values()) expect(inside(node.position)).toBe(true);
  });
  it('anda apenas por arestas das ruas, preservando o olhar', () => {
    const start = initialWalker(graph)!;
    const next = walkStep(graph, start);
    expect(next.node).not.toBe(start.node);
    expect(graph.get(start.node)!.neighbors.has(next.node)).toBe(true);
    expect(next.heading).toBe(start.heading);
    expect(cameraTarget(graph, next).from).toEqual(graph.get(next.node)!.position);
  });
  it('permite voltar e lida com ausência de vias', () => {
    const start = initialWalker(graph)!; const next = walkStep(graph, start);
    expect(walkStep(graph, next, true).node).toBe(start.node);
    expect(initialWalker(new Map())).toBeNull();
  });
});
