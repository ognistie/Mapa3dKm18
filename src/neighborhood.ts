import { booleanPointInPolygon, point, bearing, distance, destination, bbox, lineString, length, along } from '@turf/turf';
import type { Feature, FeatureCollection, LineString, Polygon, Position } from 'geojson';
import rawBoundary from './region.json';
export const BOUNDARY = rawBoundary as Feature<Polygon>;
export const EXTENT = bbox(BOUNDARY);
export const CENTER: [number, number] = [-46.7988, -23.529];
export function inside(p: Position) { return booleanPointInPolygon(point(p), BOUNDARY); }
export type StreetInfo = { name: string; width?: number; sidewalkWidth?: number; curbHeight?: number; widthSource?: string };
export type StreetNode = StreetInfo & { id: string; position: [number, number]; neighbors: Set<string>; edges?: Map<string, StreetInfo> };
export type StreetGraph = Map<string, StreetNode>;
export type Walker = { node: string; heading: number };
const key = (p: Position) => `${p[0].toFixed(7)},${p[1].toFixed(7)}`;
export function buildStreetGraph(streets: FeatureCollection<LineString>): StreetGraph {
  const graph: StreetGraph = new Map();
  for (const street of streets.features) {
    const coords = street.geometry.coordinates;
    for (let i = 1; i < coords.length; i++) {
      const segment = lineString([coords[i - 1], coords[i]]);
      const meters = length(segment, { units: 'meters' });
      const steps = Math.max(1, Math.ceil(meters / 3));
      let previous: StreetNode | null = null;
      for (let step = 0; step <= steps; step++) {
        const p = step === 0 ? coords[i - 1] : step === steps ? coords[i] : along(segment, meters * step / steps, { units: 'meters' }).geometry.coordinates;
        if (!inside(p)) { previous = null; continue; }
        const id = key(p);
        const info: StreetInfo = { name: street.properties?.name ?? 'Via local', width: street.properties?.width, sidewalkWidth: street.properties?.sidewalkWidth, curbHeight: street.properties?.curbHeight, widthSource: street.properties?.widthSource };
        const node: StreetNode = graph.get(id) ?? { id, position: [p[0], p[1]] as [number, number], neighbors: new Set<string>(), edges: new Map(), ...info };
        graph.set(id, node);
        if (previous && previous.id !== id) { previous.neighbors.add(id); node.neighbors.add(previous.id); previous.edges?.set(id, info); node.edges?.set(previous.id, info); }
        previous = node;
      }
    }
  }
  return graph;
}
export function nearestNode(graph: StreetGraph, p: Position, preferredStreet?: string): StreetNode | null {
  let nearest: StreetNode | null = null; let best = Infinity;
  for (const node of graph.values()) { if (preferredStreet && node.name !== preferredStreet) continue; const d = distance(p, node.position); if (node.neighbors.size && d < best) { nearest = node; best = d; } }
  return nearest;
}
export function initialWalker(graph: StreetGraph, p: Position = CENTER, preferredStreet?: string): Walker | null {
  const node = nearestNode(graph, p, preferredStreet) ?? nearestNode(graph, p); if (!node) return null;
  const neighbor = graph.get([...node.neighbors][0])!;
  return { node: node.id, heading: bearing(node.position, neighbor.position) };
}
export function walkStep(graph: StreetGraph, state: Walker, backwards = false): Walker {
  const current = graph.get(state.node); if (!current) return state;
  const heading = state.heading + (backwards ? 180 : 0);
  let candidate: StreetNode | null = null; let best = 105;
  for (const id of current.neighbors) {
    const node = graph.get(id)!; const b = bearing(current.position, node.position);
    const diff = Math.abs(((b - heading + 540) % 360) - 180);
    if (diff < best) { best = diff; candidate = node; }
  }
  return candidate ? { node: candidate.id, heading: state.heading } : state;
}
export function cameraTarget(graph: StreetGraph, walker: Walker) {
  const p = graph.get(walker.node)!.position;
  const target = destination(p, 25, walker.heading, { units: 'meters' }).geometry.coordinates;
  return { from: p, to: [target[0], target[1]] as [number, number] };
}
