// Clip the existing, unioned walk surfaces for the Blender study; preserve holes.
import fs from "node:fs";
import { intersect, featureCollection, feature, bboxPolygon } from "@turf/turf";
const origin = [-46.8043323, -23.5274567];
const bounds = [
  origin[0] - 75 / 102110,
  origin[1] - 75 / 110753,
  origin[0] + 75 / 102110,
  origin[1] + 75 / 110753,
];
const walk = JSON.parse(
  fs.readFileSync(new URL("../public/data/walk.json", import.meta.url), "utf8"),
);
fs.mkdirSync(new URL("../art/km18/", import.meta.url), { recursive: true });
fs.writeFileSync(
  new URL("../art/km18/study-ground.json", import.meta.url),
  JSON.stringify(
    Object.fromEntries(
      ["asphalt", "sidewalk"].map((k) => [
        k,
        intersect(featureCollection([feature(walk[k]), bboxPolygon(bounds)]))
          ?.geometry,
      ]),
    ),
  ),
);
