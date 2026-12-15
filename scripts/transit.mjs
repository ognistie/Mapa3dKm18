import fs from "node:fs";
import {
  booleanPointInPolygon,
  length,
  lineString,
  lineSplit,
  polygonToLine,
  lineIntersect,
} from "@turf/turf";
const read = (f) => fs.readFileSync(f, "utf8");
const area = JSON.parse(read("src/region.json"));
const trips = new Map(
  read(".cache/trips.txt")
    .trim()
    .split(/\r?\n/)
    .slice(1)
    .map((r) => [r.split(",").at(-1), r.split(",")[0]]),
);
const spans = [];
let last = "",
  path = [];
function end() {
  if (path.length >= 3 && length(lineString(path)) > 0.18 && trips.has(last))
    spans.push({ line: trips.get(last), path });
  path = [];
}
for (const row of read(".cache/shapes.txt").split(/\r?\n/)) {
  const [id, y, x] = row.split(","),
    p = [+x, +y];
  if (last !== id) end();
  last = id;
  if (
    +x < -46.81 ||
    +x > -46.78 ||
    +y < -23.54 ||
    +y > -23.52 ||
    !Number.isFinite(+x + +y) ||
    !booleanPointInPolygon(p, area)
  ) {
    if (path.length) end();
    continue;
  }
  if (
    path.length &&
    lineIntersect(lineString([path.at(-1), p]), polygonToLine(area)).features
      .length
  )
    end();
  path.push(p);
}
end();
spans.sort((a, b) => length(lineString(b.path)) - length(lineString(a.path)));
const out = spans.filter(
  (s, i) => spans.findIndex((t) => t.line === s.line) === i,
);
console.log(
  out.length,
  out.slice(0, 6).map((s) => [s.line, s.path.length]),
);
fs.writeFileSync("src/transit.json", JSON.stringify(out));
