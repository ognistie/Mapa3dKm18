// IBGE CNEFE 2022, municipality 3534401. Publish street and number only.
import { readFileSync, writeFileSync } from "node:fs";
import { booleanPointInPolygon } from "@turf/turf";
const boundary = JSON.parse(readFileSync("src/region.json"));
const rows = new Map();
for (const line of readFileSync(".cache/3534401_OSASCO.csv", "utf8").split(
  "\n",
)) {
  const a = line.split(";"),
    x = Number(a[26]),
    y = Number(a[25]);
  if (
    !(
      x > -46.81 &&
      x < -46.78 &&
      y > -23.54 &&
      y < -23.52 &&
      Number(a[13]) > 0 &&
      a[12] &&
      booleanPointInPolygon([x, y], boundary)
    )
  )
    continue;
  const key =
    a
      .slice(10, 13)
      .filter(Boolean)
      .join(" ")
      .toLowerCase()
      .replace(/\b\w/g, (c) => c.toUpperCase()) +
    ", " +
    a[13];
  if (!rows.has(key)) rows.set(key, [key, x, y]);
}
writeFileSync("public/data/addresses.json", JSON.stringify([...rows.values()]));
console.log(
  rows.size,
  [...rows.keys()].filter((k) => k.includes("Zanco")).slice(0, 3),
);
