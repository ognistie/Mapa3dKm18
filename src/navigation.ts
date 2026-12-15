import type { StreetGraph, StreetInfo } from './neighborhood';
export type Position2 = [number, number];
export type Cursor = { from: string; to: string | null; offset: number; direction: 1 | -1; heading: number; blocked: boolean; street?: StreetInfo };
export function angleDelta(from: number, to: number) { return ((to - from + 540) % 360 + 360) % 360 - 180; }
export function metersBetween(a: Position2, b: Position2) { return Math.hypot((b[0] - a[0]) * 102100, (b[1] - a[1]) * 111320); }
export function headingBetween(a: Position2, b: Position2) { return Math.atan2((b[0] - a[0]) * 102100, (b[1] - a[1]) * 111320) * 180 / Math.PI; }
export function cursorPosition(graph: StreetGraph, cursor: Cursor): Position2 {
  const a = graph.get(cursor.from)!.position;
  if (!cursor.to) return a;
  const b = graph.get(cursor.to)!.position;
  const t = Math.max(0, Math.min(1, cursor.offset / (metersBetween(a, b) || 1)));
  return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
}
export function advanceCursor(graph: StreetGraph, input: Cursor, signedMeters: number): Cursor {
  const cursor = { ...input, blocked: false };
  if (!Number.isFinite(signedMeters) || signedMeters === 0) return cursor;
  const direction = signedMeters > 0 ? 1 : -1;
  let remaining = Math.min(Math.abs(signedMeters), 20);
  if (cursor.to && direction !== cursor.direction) {
    const size = metersBetween(graph.get(cursor.from)!.position, graph.get(cursor.to)!.position);
    [cursor.from, cursor.to] = [cursor.to, cursor.from]; cursor.offset = size - cursor.offset;
  }
  cursor.direction = direction;
  for (let safety = 0; remaining > 1e-7 && safety < 100; safety++) {
    const node = graph.get(cursor.from)!;
    if (!cursor.to) {
      const wanted = cursor.heading + (direction === -1 ? 180 : 0);
      let best = 100;
      for (const id of node.neighbors) {
        const delta = Math.abs(angleDelta(wanted, headingBetween(node.position, graph.get(id)!.position)));
        if (delta < best) { best = delta; cursor.to = id; }
      }
      if (!cursor.to) { cursor.blocked = true; break; }
    }
    const size = metersBetween(node.position, graph.get(cursor.to)!.position);
    cursor.street = node.edges?.get(cursor.to) ?? node;
    const step = Math.min(remaining, Math.max(0, size - cursor.offset));
    cursor.offset += step; remaining -= step;
    if (cursor.offset >= size - 1e-7) { cursor.from = cursor.to; cursor.to = null; cursor.offset = 0; }
  }
  return cursor;
}
export function followCurve(graph: StreetGraph, cursor: Cursor, dt: number): Cursor {
  if (!cursor.to) return cursor;
  const tangent = headingBetween(graph.get(cursor.from)!.position, graph.get(cursor.to)!.position) + (cursor.direction < 0 ? 180 : 0);
  const delta = angleDelta(cursor.heading, tangent);
  // Follow gentle bends; a deliberate sideward look is preserved for choosing intersections.
  return Math.abs(delta) < 45 ? { ...cursor, heading: cursor.heading + delta * (1 - Math.exp(-dt * 2)) } : cursor;
}
