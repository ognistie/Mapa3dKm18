import { memo } from "react";
import type { FeatureCollection, LineString } from "geojson";
import { BOUNDARY, EXTENT } from "./neighborhood";
import type { Position2 } from "./navigation";
const xy = (p: number[]) => [
  12 + ((p[0] - EXTENT[0]) / (EXTENT[2] - EXTENT[0])) * 156,
  108 - ((p[1] - EXTENT[1]) / (EXTENT[3] - EXTENT[1])) * 96,
];
const Background = memo(function Background({
  roads,
}: {
  roads: FeatureCollection<LineString>;
}) {
  return (
    <>
      <polygon
        points={BOUNDARY.geometry.coordinates[0]
          .map((p) => xy(p).join(","))
          .join(" ")}
        fill="#e0e6d6"
        stroke="#64836c"
        strokeWidth="1"
      />
      {roads.features.map((f, i) => (
        <polyline
          key={i}
          points={f.geometry.coordinates.map((p) => xy(p).join(",")).join(" ")}
          fill="none"
          stroke="#fff"
          strokeWidth="0.7"
        />
      ))}
    </>
  );
});
export default function MiniMap({
  roads,
  position,
  heading,
  path,
  onPick,
}: {
  roads: FeatureCollection<LineString>;
  position: Position2;
  heading: number;
  onPick: (p: Position2) => void;
  path?: Position2[];
}) {
  const [x, y] = xy(position);
  return (
    <div className="mini-map" aria-label="Minimapa com posição e direção">
      <div>
        <strong>KM 18</strong>
        <span>N ↑</span>
      </div>
      <svg
        style={{ pointerEvents: "auto", cursor: "crosshair" }}
        onClick={(e) => {
          const svg = e.currentTarget,
            m = svg.getScreenCTM();
          if (!m) return;
          const p = new DOMPoint(e.clientX, e.clientY).matrixTransform(
            m.inverse(),
          );
          onPick([
            EXTENT[0] + ((p.x - 12) / 156) * (EXTENT[2] - EXTENT[0]),
            EXTENT[1] + ((108 - p.y) / 96) * (EXTENT[3] - EXTENT[1]),
          ]);
        }}
        viewBox="0 0 180 120"
        role="img"
        aria-label="Sua posição dentro do bairro"
      >
        <Background roads={roads} />
        {path && (
          <polyline
            points={path.map((p) => xy(p).join(",")).join(" ")}
            fill="none"
            stroke="#00766c"
            strokeWidth="2"
          />
        )}
        <circle cx={x} cy={y} r="5" fill="#fff" />
        <path
          d="M 0 -7 L 4 5 L 0 3 L -4 5 Z"
          transform={`translate(${x} ${y}) rotate(${heading})`}
          fill="#ae7625"
        />
      </svg>
    </div>
  );
}
