import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import * as T from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { grade } from "./elevation";
import {
  dist,
  local,
  projection,
  rings,
  type World,
  type XZ,
} from "./walk-world";
import type { Place } from "./places";
import parks from "./parks.json";
import type { Polygon } from "geojson";
import { drape } from "./terrain";
import { booleanPointInPolygon } from "@turf/turf";
import { geo } from "./walk-world";
type Segment = { a: XZ; b: XZ; width: number; name: string };
export async function loadKit(signal: AbortSignal) {
  const url = import.meta.env.BASE_URL + "models/km18.glb";
  const response = await fetch(url, { signal });
  if (!response.ok) throw Error("Mobiliário indisponível");
  const gltf = await new GLTFLoader().parseAsync(
    await response.arrayBuffer(),
    "",
  );
  const result = new Map<string, T.BufferGeometry>();
  gltf.scene.traverse((obj) => {
    if (obj instanceof T.Mesh) {
      result.set(obj.name, obj.geometry);
      obj.material.dispose();
    }
  });
  for (const key of ["Abrigo", "Banco", "Vitrine"])
    if (!result.has(key)) throw Error("Modelo incompleto");
  // Optional original asset pack. Keep the previous kit available if it fails.
  try {
    const pro = await fetch(import.meta.env.BASE_URL + "models/kit-small.glb", {
      signal,
    });
    if (!pro.ok) throw Error("HTTP " + pro.status);
    {
      const models = await new GLTFLoader()
        .setMeshoptDecoder(MeshoptDecoder)
        .parseAsync(await pro.arrayBuffer(), "");
      models.scene.traverse((obj) => {
        if (obj instanceof T.Mesh) {
          // The generator exports one identity-transform, vertex-coloured mesh per module.
          result.set(obj.name, obj.geometry);
          const materials = Array.isArray(obj.material)
            ? obj.material
            : [obj.material];
          materials.forEach((m) => m.dispose());
        }
      });
    }
  } catch (error) {
    if (signal.aborted) throw error;
    console.warn("Kit detalhado indisponível; usando o kit básico.", error);
  }
  for (const file of ["copas", "baptistone"]) try {
    const response = await fetch(import.meta.env.BASE_URL + "models/" + file + ".glb", {signal});
    if (!response.ok) throw Error(String(response.status));
    const trees = await new GLTFLoader().parseAsync(await response.arrayBuffer(), "");
    trees.scene.traverse(obj => {
      if (obj instanceof T.Mesh) {
        if (obj.geometry.hasAttribute("color")) result.set(obj.name, obj.geometry);
        obj.material.dispose();
      }
    });
  } catch (error) {
    if (signal.aborted) throw error;
    console.warn("Detalhes opcionais indisponíveis: " + file, error);
  }
  return result;
}
export type Kit = Awaited<ReturnType<typeof loadKit>>;
function panel(text: string, tint: string) {
  const canvas = document.createElement("canvas");
  canvas.width = 768;
  canvas.height = 96;
  const ctx = canvas.getContext("2d")!;
  ctx.fillStyle = tint;
  ctx.fillRect(0, 0, 768, 96);
  ctx.fillStyle = "#fff";
  ctx.font = "bold 55px Arial";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(text, 384, 50, 715);
  const texture = new T.CanvasTexture(canvas);
  texture.colorSpace = T.SRGBColorSpace;
  texture.anisotropy = 4;
  return new T.Mesh(
    new T.PlaneGeometry(4.87, 0.58),
    new T.MeshBasicMaterial({ map: texture, toneMapped: false }),
  );
}
export function kitScene(
  scene: T.Scene,
  kit: Kit,
  w: World,
  places: Place[],
  segments: Segment[],
) {
  const material = new T.MeshStandardMaterial({
    vertexColors: true,
    roughness: 0.72,
  });
  const props: T.Group[] = [],
    fronts = new Set<string>(),
    shops = new Map<string, XZ>();
  function add(key: string, p: XZ, angle: number) {
    const group = new T.Group(),
      mesh = new T.Mesh(kit.get(key)!, material);
    mesh.castShadow = mesh.receiveShadow = true;
    group.add(mesh);
    group.position.set(p.x, grade(p.x, p.z), p.z);
    group.rotation.y = angle;
    scene.add(group);
    props.push(group);
    return group;
  }
  function roadFor(p: XZ, name: string) {
    let score = Infinity,
      road: Segment | undefined;
    for (const s of segments) {
      if (s.width < 4 || dist(s.a, s.b) < 0.2) continue;
      const d = dist(p, projection(p, s.a, s.b)) + (s.name === name ? 0 : 8);
      if (d < score) {
        score = d;
        road = s;
      }
    }
    return road;
  }
  for (const place of places) {
    const { name, referenceStreet, category, subtype } = place.properties;
    if (
      !["comercio", "servico", "onibus"].includes(category) ||
      subtype === "fuel"
    )
      continue;
    const p = local(place.geometry.coordinates),
      road = roadFor(p, referenceStreet);
    if (!road) continue;
    const q = projection(p, road.a, road.b),
      angle = Math.atan2(q.x - p.x, q.z - p.z);
    if (category === "onibus") {
      if (!place.properties.shelter && !place.properties.bench) continue;
      const floor = w.floor(p);
      if (place.properties.shelter)
        add(
          kit.has("AbrigoPro") ? "AbrigoPro" : "Abrigo",
          p,
          angle,
        ).position.y += floor;
      if (place.properties.bench)
        add(kit.has("BancoPro") ? "BancoPro" : "Banco", p, angle).position.y +=
          floor;
      for (const u of place.properties.shelter
        ? [-1.52, -1, -0.5, 0, 0.5, 1, 1.52]
        : [-0.72, 0, 0.72])
        w.props.push({
          p: { x: p.x + Math.cos(angle) * u, z: p.z - Math.sin(angle) * u },
          r: 0.26,
        });
      continue;
    }
    // Associate only an unoccupied, road-facing span close to a registered POI.
    let best = Infinity,
      candidate:
        | { a: XZ; angle: number; width: number; key: string }
        | undefined;
    for (const wall of w.walls) {
      const r = wall.shape[0];
      if (wall.height < 3 || dist(r[0], p) > 75) continue;
      for (let i = 1; i < r.length; i++) {
        const a = r[i - 1],
          b = r[i],
          len = dist(a, b),
          key = wall.id + "-" + i;
        if (len < 3.35 || fronts.has(key) || dist(p, projection(p, a, b)) > 11)
          continue;
        const width = Math.min(6.5, len - 0.12);
        const dx = (b.x - a.x) / len,
          dz = (b.z - a.z) / len,
          u = Math.max(
            width / 2,
            Math.min(len - width / 2, (p.x - a.x) * dx + (p.z - a.z) * dz),
          );
        const anchor = { x: a.x + dx * u, z: a.z + dz * u };
        const toward = { x: q.x - anchor.x, z: q.z - anchor.z },
          d = dist(q, anchor);
        const dot = (toward.x * dz - toward.z * dx) / (d || 1);
        if (d < road.width / 2 || Math.abs(dot) < 0.68 || d > 34) continue;
        const nx = Math.sign(dot) * dz,
          nz = -Math.sign(dot) * dx;
        const clear = { x: anchor.x + nx * 0.56, z: anchor.z + nz * 0.56 };
        const cost = dist(p, anchor) + 0.44 * d + 3 * (1 - Math.abs(dot));
        if (cost >= best || w.blocked(clear, 0.085)) continue;
        best = cost;
        candidate = { a: anchor, angle: Math.atan2(nx, nz), width, key };
      }
    }
    if (!candidate) continue;
    const g = add("Vitrine", candidate.a, candidate.angle);
    g.scale.x = candidate.width / 5;
    g.position.y += 0.08;
    const label = panel(
      name,
      ["#14485a", "#a43d24", "#186158", "#27364a"][name.length % 4],
    );
    label.position.set(0, 2.72, 0.29);
    g.add(label);
    fronts.add(candidate.key);
    shops.set(place.id, candidate.a);
  }
  const green = new T.MeshStandardMaterial({ color: 0x768658, roughness: 1 });
  for (const f of parks.features) {
    const poly = f.geometry as Polygon,
      ring = rings(poly)[0][0];
    const shape = new T.Shape(ring.map((p) => new T.Vector2(p.x, -p.z)));
    const grass = new T.Mesh(
      drape(
        new T.ShapeGeometry(shape)
          .rotateX(-Math.PI / 2)
          .translate(0, -0.045, 0),
        4,
      ),
      green,
    );
    grass.receiveShadow = true;
    scene.add(grass);
    const mid = {
      x: ring.reduce((v, p) => v + p.x, 0) / ring.length,
      z: ring.reduce((v, p) => v + p.z, 0) / ring.length,
    };
    let count = 0;
    for (const a of ring) {
      const p = { x: a.x * 0.7 + mid.x * 0.3, z: a.z * 0.7 + mid.z * 0.3 };
      if (
        !booleanPointInPolygon(geo(p), poly) ||
        w.blocked(p, 1) ||
        w.floor(p) ||
        props.some((v) => dist(v.position, p) < 6)
      )
        continue;
      add(
        kit.has("BancoPro") ? "BancoPro" : "Banco",
        p,
        Math.atan2(mid.x - p.x, mid.z - p.z),
      );
      w.props.push({ p, r: 0.75 });
      if (++count >= 4) break;
    }
  }
  return {
    fronts,
    shops,
    update: (p: XZ) => {
      for (const g of props) g.visible = dist(p, g.position) < 88;
    },
  };
}
