import { KTX2Loader } from "three/examples/jsm/loaders/KTX2Loader.js";
import { traffic } from "./traffic";
import { fitLot } from "./lot";
import parks from "./parks.json";
import { geo } from "./walk-world";
import { booleanPointInPolygon } from "@turf/turf";
import type { Polygon } from "geojson";
import { kitScene, type Kit } from "./street-kit";
import { strollers } from "./strollers";
import { grade } from "./elevation";
import { drape, humps } from "./terrain";
import * as T from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import type { SceneData } from "./urban-scene";
import type { Place } from "./places";
import {
  dist,
  local,
  projection,
  rings,
  type Land,
  type World,
  type XZ,
} from "./walk-world";
import { BOUNDARY } from "./neighborhood";

// Preserve joined road edges. Bin triangles without cutting faces or creating tile seams.
function groundTiles(
  geometry: T.BufferGeometry,
  material: T.Material,
  scene: T.Scene,
) {
  const pos = geometry.attributes.position,
    idx = geometry.index;
  const buckets = new Map<string, number[]>();
  for (let i = 0; i < (idx?.count ?? pos.count); i += 3) {
    const a = idx ? idx.getX(i) : i,
      b = idx ? idx.getX(i + 1) : i + 1,
      c = idx ? idx.getX(i + 2) : i + 2;
    const k =
      Math.floor(pos.getX(a) / 110) + "," + Math.floor(pos.getZ(a) / 110);
    if (!buckets.has(k)) buckets.set(k, []);
    buckets.get(k)!.push(a, b, c);
  }
  const meshes = Array.from(buckets.values(), (indices) => {
    const g = new T.BufferGeometry();
    for (const key of ["position", "normal", "uv"]) {
      const attr = geometry.attributes[key];
      const buf = new Float32Array(indices.length * attr.itemSize);
      indices.forEach((i, n) => {
        for (let j = 0; j < attr.itemSize; j++)
          buf[n * attr.itemSize + j] = attr.array[i * attr.itemSize + j];
      });
      g.setAttribute(key, new T.BufferAttribute(buf, attr.itemSize));
    }
    g.computeBoundingSphere();
    const mesh = new T.Mesh(g, material);
    mesh.receiveShadow = true;
    mesh.visible = false;
    scene.add(mesh);
    return mesh;
  });
  geometry.dispose();
  return (p: XZ) => {
    for (const mesh of meshes) {
      const s = mesh.geometry.boundingSphere!;
      mesh.visible = dist(p, s.center) < s.radius + 126;
    }
  };
}
function outline(poly: XZ[][]) {
  const points = poly.map((r) =>
    r.slice(0, -1).map((p) => new T.Vector2(p.x, -p.z)),
  );
  const shape = new T.Shape(points[0]);
  shape.holes = points.slice(1).map((r) => new T.Path(r));
  return shape;
}
function grain(tile: boolean, finish?: string) {
  const c = document.createElement("canvas");
  c.width = c.height = 256;
  const ctx = c.getContext("2d")!,
    im = ctx.createImageData(256, 256);
  for (let i = 0; i < im.data.length; i += 4) {
    const v = 201 + Math.random() * 54;
    im.data.set([v, v, v, 255], i);
  }
  ctx.putImageData(im, 0, 0);
  if (tile) {
    ctx.strokeStyle = "#999";
    ctx.lineWidth = 3;
    ctx.strokeRect(0, 0, 256, 256);
  }
  const tex = new T.CanvasTexture(c);
  if (finish) {
    const img = new Image();
    img.onload = () => {
      ctx.globalAlpha = 0.4;
      ctx.drawImage(img, 0, 0, 256, 256);
      tex.needsUpdate = true;
    };
    img.src = finish;
  }
  tex.wrapS = tex.wrapT = T.RepeatWrapping;
  tex.anisotropy = 4;
  tex.repeat.setScalar(tile ? 0.72 : 0.48);
  tex.colorSpace = T.SRGBColorSpace;
  return tex;
}
type Box = [number, number, number, number, number, number, string, number?];
function instances(
  items: Box[],
  geo: T.BufferGeometry,
  material: T.Material,
  absolute = false,
) {
  const mesh = new T.InstancedMesh(geo, material, items.length),
    obj = new T.Object3D();
  items.forEach(([x, y, z, w, h, d, color, a = 0], i) => {
    obj.position.set(x, absolute ? y : y + grade(x, z), z);
    if (!absolute && y < 0.1) {
      const right = grade(x + 0.5, z) - grade(x - 0.5, z),
        down = grade(x, z + 0.5) - grade(x, z - 0.5);
      obj.quaternion.setFromUnitVectors(
        new T.Vector3(0, 1, 0),
        new T.Vector3(-right, 1, -down).normalize(),
      );
      obj.rotateY(a);
    } else obj.rotation.set(0, a, 0);

    obj.scale.set(w, h, d);
    obj.updateMatrix();
    mesh.setMatrixAt(i, obj.matrix);
    mesh.setColorAt(i, new T.Color(color));
  });
  mesh.castShadow = mesh.receiveShadow = true;
  return mesh;
}
export function district(
  scene: T.Scene,
  data: SceneData,
  land: Land,
  w: World,
  places: Place[],
  kit: Kit | null,
  renderer: T.WebGLRenderer,
) {
  const box = new T.BoxGeometry(),
    leaf = new T.IcosahedronGeometry(0.5, 1),
    mat = new T.MeshStandardMaterial({ roughness: 0.83 });
  const verts = leaf.attributes.position;
  for (let i = 0; i < verts.count; i++) {
    const x = verts.getX(i),
      y = verts.getY(i),
      z = verts.getZ(i),
      v = 1 + 0.13 * Math.sin(x * 35 + y * 27 + z * 17);
    verts.setXYZ(i, x * v, y * v, z * v);
  }
  leaf.computeVertexNormals();
  const loader = new KTX2Loader()
    .setTranscoderPath(import.meta.env.BASE_URL + "basis/")
    .setWorkerLimit(1)
    .detectSupport(renderer);
  let live = true;
  const finish = (key: string, tile: boolean) => {
    const mat = new T.MeshStandardMaterial({
      map: grain(tile),
      roughness: 0.92,
    });
    loader.load(
      import.meta.env.BASE_URL + "basis/" + key + ".ktx2",
      (tex) => {
        if (!live) {
          tex.dispose();
          return;
        }
        tex.wrapS = tex.wrapT = T.RepeatWrapping;
        tex.repeat.setScalar(tile ? 0.72 : 0.48);
        tex.colorSpace = T.SRGBColorSpace;
        mat.map?.dispose();
        mat.map = tex;
        mat.needsUpdate = true;
      },
      undefined,
      () => {
        if (live) console.warn("Textura procedural usada para " + key);
      },
    );
    return mat;
  };
  const plaster = finish("plaster", false);
  plaster.vertexColors = true;
  const floors: Array<(p: XZ) => void> = [];
  scene.add(humps());
  floors.push(
    groundTiles(
      drape(
        new T.ShapeGeometry(rings(BOUNDARY.geometry).map(outline))
          .rotateX(-Math.PI / 2)
          .translate(0, -0.095, 0),
        11,
      ),
      new T.MeshStandardMaterial({ color: 0x92a264, map: grain(false) }),
      scene,
    ),
  );
  for (const elevated of [false, true]) {
    const shapes = rings(elevated ? land.sidewalk : land.asphalt).map(outline);
    const geometry = elevated
      ? new T.ExtrudeGeometry(shapes, { depth: 0.15, bevelEnabled: false })
      : new T.ShapeGeometry(shapes);
    floors.push(
      groundTiles(
        drape(geometry.rotateX(-Math.PI / 2), 5),
        Object.assign(finish(elevated ? "concrete" : "asphalt", elevated), {
          color: new T.Color(elevated ? 0xfff6e9 : 0x90969a),
        }),
        scene,
      ),
    );
  }
  const segments = data.streets.features.flatMap((f) => {
    const coords = f.geometry.coordinates.map(local);
    return coords.slice(1).map((b, i) => ({
      a: coords[i],
      b,
      width: Number(f.properties?.width),
      name: f.properties?.name ?? "",
      walk: Number(f.properties?.sidewalkWidth),
    }));
  });
  const furnitureKit = kit ? kitScene(scene, kit, w, places, segments) : null;
  const boxes: Box[] = [],
    leaves: Box[] = [],
    detailedTrees: Box[] = [],
    flowers: Box[] = [];
  const proTree = kit?.get("ArvoreOiti");
  const proFlower = kit?.get("Floreira");
  const assetMaterial = new T.MeshStandardMaterial({
    vertexColors: true,
    roughness: 0.86,
  });
  for (const f of parks.features) {
    const polygon = f.geometry as Polygon,
      ring = rings(polygon)[0][0];
    const left = Math.min(...ring.map((p) => p.x)),
      right = Math.max(...ring.map((p) => p.x)),
      north = Math.min(...ring.map((p) => p.z)),
      south = Math.max(...ring.map((p) => p.z));
    const center = (left + right) / 2;
    for (let z = north + 1; z < south; z += 1.8) {
      if (
        booleanPointInPolygon(geo({ x: center, z }), polygon) &&
        !w.blocked({ x: center, z }, 0.1)
      )
        boxes.push([center, -0.009, z, 2.5, 0.03, 1.81, "#dcc8af"]);
    }
    for (let x = left + 3; x < right; x += 7)
      for (let z = north + 4; z < south; z += 9) {
        if (
          Math.abs(x - center) < 2.4 ||
          !booleanPointInPolygon(geo({ x, z }), polygon) ||
          w.blocked({ x, z }, 0.5) ||
          w.floor({ x, z })
        )
          continue;
        w.props.push({ p: { x, z }, r: 0.16 });
        const h = 3.2 + Math.cos(z) * 0.75;
        if (proTree) {
          detailedTrees.push([x, 0, z, 1, 1, 1, "#ffffff", x + z]);
          const q = { x: x + 2.4, z };
          if (
            proFlower &&
            booleanPointInPolygon(geo(q), polygon) &&
            !w.blocked(q, 1) &&
            !w.floor(q)
          ) {
            flowers.push([q.x, 0, q.z, 1, 1, 1, "#ffffff"]);
            w.props.push({ p: q, r: 0.95 });
          }
          continue;
        }
        boxes.push([x, h / 2, z, 0.26, h, 0.26, "#644335"]);
        for (let j = 0; j < 6; j++)
          leaves.push([
            x + Math.sin(2.4 * j) * 1.05,
            h + j * 0.32,
            z + Math.cos(2.4 * j) * 1.05,
            2.64,
            2.8,
            2.66,
            ["#365c2d", "#659839", "#8ab74a"][j % 3],
          ]);
      }
  }
  const crossings = land.crossings.map(local);
  for (const p of crossings) {
    const road = segments.find(
      (s) => s.width >= 4 && dist(p, projection(p, s.a, s.b)) < 0.25,
    );
    if (!road) continue;
    const { a, b, width } = road,
      angle = Math.atan2(a.z - b.z, b.x - a.x);
    for (let j = -width / 2 + 0.55; j < width / 2 - 0.2; j += 0.8)
      boxes.push([
        p.x + Math.sin(angle) * j,
        0.009,
        p.z + Math.cos(angle) * j,
        2.55,
        0.014,
        0.43,
        "#f5f0da",
        angle,
      ]);
  }
  for (const [index, { a, b, width, walk }] of segments.entries()) {
    const len = dist(a, b),
      dx = (b.x - a.x) / len,
      dz = (b.z - a.z) / len;
    if (width >= 6)
      for (let j = 4; j < len - 3; j += 6) {
        const p = { x: a.x + j * dx, z: a.z + j * dz };
        if (!crossings.some((c) => dist(c, p) < 4))
          boxes.push([
            p.x,
            0.006,
            p.z,
            2.6,
            0.01,
            0.088,
            "#f4ce70",
            Math.atan2(-dz, dx),
          ]);
      }
    if (!walk) continue;
    // Parked cars are decorative. Only use long stretches clear of crossings and junctions.
    if (width >= 6 && len > 31) {
      const side = index % 2 ? 1 : -1,
        angle = Math.atan2(-dz, dx);
      for (let j = 14; j < len - 9; j += 39) {
        const x = a.x + j * dx - side * dz * (width / 2 - 1.04),
          z = a.z + j * dz + side * dx * (width / 2 - 1.04);
        if (
          crossings.some((c) => dist(c, { x, z }) < 7) ||
          segments.some(
            (s) =>
              s.a !== a && dist({ x, z }, projection({ x, z }, s.a, s.b)) < 5,
          )
        )
          continue;
        const paint = ["#e2e6df", "#2a556d", "#bf493e", "#577777", "#c8c6b9"][
          (index + j) % 5
        ];
        function item(
          u: number,
          v: number,
          y: number,
          w: number,
          h: number,
          d: number,
          color: string,
        ) {
          boxes.push([
            x + dx * u - dz * v,
            y,
            z + dz * u + dx * v,
            w,
            h,
            d,
            color,
            angle,
          ]);
        }
        item(0, 0, 0.62, 3.91, 0.65, 1.69, paint);
        item(-0.19, 0, 1.15, 2.39, 0.53, 1.51, "#243c4b");
        item(-0.19, 0, 1.445, 2.37, 0.099, 1.53, paint);
        item(-0.1, 0, 1.16, 0.12, 0.55, 1.54, paint);
        for (const t of [-1, 1]) {
          item(1.96, 0.56 * t, 0.75, 0.04, 0.16, 0.38, "#fff4d5");
          item(-1.96, 0.56 * t, 0.75, 0.04, 0.17, 0.36, "#bd281c");
          for (const v of [-1, 1]) {
            item(1.24 * t, 0.78 * v, 0.32, 0.61, 0.62, 0.21, "#1f2530");
            item(1.24 * t, 0.89 * v, 0.32, 0.32, 0.32, 0.033, "#a1aaab");
          }
        }
        for (const u of [-1.28, 0, 1.28])
          w.props.push({ p: { x: x + dx * u, z: z + dz * u }, r: 0.86 });
      }
    }
    for (let j = 10; j < len - 7; j += 14) {
      const side = (index + Math.round(j / 17)) % 2 ? 1 : -1;
      const x = a.x + j * dx - side * dz * (width / 2 + 0.43),
        z = a.z + j * dz + side * dx * (width / 2 + 0.43);
      if (
        w.blocked({ x, z }, 0.22) ||
        !w.floor({ x, z }) ||
        crossings.some((c) => dist(c, { x, z }) < 3)
      )
        continue;
      w.props.push({ p: { x, z }, r: 0.15 });
      if ((index + j) % 3 === 0) {
        const angle = Math.atan2(-dz, dx);
        if (j + 14 < len - 7) {
          for (const h of [4.35, 4.58])
            boxes.push([
              x + dx * 7,
              h,
              z + dz * 7,
              14,
              0.026,
              0.026,
              "#263945",
              angle,
            ]);
          boxes.push([
            x + dx * 14,
            2.45,
            z + dz * 14,
            0.1,
            4.65,
            0.1,
            "#536066",
          ]);
          w.props.push({ p: { x: x + 14 * dx, z: z + 14 * dz }, r: 0.12 });
        }
        for (let k = -2; k <= 2; k++)
          boxes.push([
            x + dx * k * 0.13 + dz * side * 0.63,
            0.018,
            z + dz * k * 0.13 - dx * side * 0.63,
            0.09,
            0.022,
            0.38,
            "#273436",
            angle,
          ]);

        boxes.push(
          [x, 2.65, z, 0.12, 5, 0.12, "#46545b"],
          [
            x + side * dz * 0.57,
            5.1,
            z - side * dx * 0.57,
            0.18,
            0.13,
            1.38,
            "#47535b",
            Math.atan2(-dz, dx),
          ],
          [x + side * dz, 5, z - side * dx, 0.32, 0.09, 0.54, "#ffefbd"],
        );
      } else if ((index + j) % 7 === 0) {
        boxes.push(
          [x, 0.63, z, 0.4, 0.8, 0.38, "#246b5b"],
          [x, 1.05, z, 0.45, 0.09, 0.42, "#233b40"],
        );
      } else {
        if (proTree) {
          detailedTrees.push([x, 0.15, z, 0.82, 0.82, 0.82, "#ffffff", index]);
          continue;
        }
        boxes.push([x, 1.65, z, 0.21, 3, 0.21, "#745540"]);
        for (let i = 0; i < 11; i++)
          leaves.push([
            x + Math.sin(i * 2.4) * 1.18,
            3.2 + i * 0.16 + Math.sin(index) * 0.3,
            z + Math.cos(i * 2.4) * 1.18,
            1.65 + Math.sin(i) * 0.46,
            2.1,
            1.82,
            ["#547835", "#709448", "#486c3d", "#739d47", "#89aa52"][i % 5],
          ]);
      }
    }
  }
  const signals: { x: number; z: number; px: number; pz: number }[] = [];
  for (const f of places) {
    const { x, z } = local(f.geometry.coordinates),
      c = f.properties.category;
    if (!["semaforo", "placa", "onibus"].includes(c)) continue;
    const light = c === "semaforo",
      bus = c === "onibus",
      h = light ? 3.3 : 2.45;
    // Signal nodes often denote the junction centre. Keep the pin but offset its decorative pole.
    const s = segments.find(
      (s) =>
        dist({ x, z }, projection({ x, z }, s.a, s.b)) < 0.4 && s.width >= 4,
    );
    const shift =
      !bus && s && dist(s.a, s.b) > 0
        ? (s.width / 2 + 0.32) / dist(s.a, s.b)
        : 0;
    const px = x + (s ? (s.b.z - s.a.z) * shift : 0),
      pz = z - (s ? (s.b.x - s.a.x) * shift : 0);
    if (w.blocked({ x: px, z: pz }, 0.1)) continue;
    w.props.push({ p: { x: px, z: pz }, r: 0.12 });
    boxes.push(
      [px, h / 2, pz, 0.09, h, 0.09, "#526066"],
      [
        px,
        h,
        pz,
        light ? 0.42 : 0.59,
        light ? 1.05 : 0.6,
        0.16,
        light ? "#202b32" : bus ? "#186497" : "#b63129",
      ],
    );
    if (light) signals.push({ x, z, px, pz });
    if (light)
      ["#5a2923", "#51421c", "#16352e"].forEach((color, i) =>
        boxes.push([px, h + 0.32 - i * 0.32, pz, 0.21, 0.2, 0.18, color]),
      );
    if (bus) boxes.push([px, h, pz, 0.38, 0.2, 0.18, "#fffdfa"]);
  }
  const furniture = new Map<
    string,
    {
      x: number;
      z: number;
      boxes: Box[];
      trees: Box[];
      active?: T.InstancedMesh[];
    }
  >();
  for (const items of [boxes, leaves])
    for (const item of items) {
      const x = Math.floor(item[0] / 80) * 80 + 40,
        z = Math.floor(item[2] / 80) * 80 + 40,
        k = x + "," + z;
      if (!furniture.has(k))
        furniture.set(k, {
          x,
          z,
          boxes: [],
          trees: [],
        });
      const tile = furniture.get(k)!;
      if (items === boxes) tile.boxes.push(item);
      else if (items === leaves) tile.trees.push(item);
    }
  const sectors = new Map<
    string,
    {
      x: number;
      z: number;
      walls: World["walls"];
      shell?: T.Mesh;
      models?: T.InstancedMesh[];
      detail?: T.InstancedMesh;
      origin?: XZ;
      quality?: boolean;
    }
  >();
  for (const wall of w.walls) {
    const p = wall.shape[0][0],
      x = 80 * Math.floor(p.x / 80) + 40,
      z = 80 * Math.floor(p.z / 80) + 40,
      k = x + "," + z;
    if (!sectors.has(k)) sectors.set(k, { x, z, walls: [] });
    sectors.get(k)!.walls.push(wall);
  }
  // One level per building keeps roof edges, sills and railings together on sloping lots.
  const levels = w.walls.map(({ shape }) => {
    const values = shape[0].map((v) => grade(v.x, v.z));
    return {
      level: values.reduce((a, b) => a + b, 0) / values.length,
      base: Math.min(...values) - 0.7,
    };
  });
  const fitted = new Set<number>();
  function models(walls: World["walls"]) {
    const groups = new Map<string, Box[]>();
    if (!kit) return [];
    for (const { shape, id } of walls) {
      if (
        shape.length !== 1 ||
        shape[0].some((_, i) => furnitureKit?.fronts.has(id + "-" + i))
      )
        continue;
      const lot = fitLot(shape[0], segments, id);
      if (!lot) continue;
      const { key, x, z, nx, nz, columns,rows } = lot;
      const width=lot.width/columns,depth=lot.depth/rows
      const g = kit.get(key);
      if (!g) continue;
      const levelsAtCorners = shape[0].map((p) => grade(p.x, p.z));
      if (Math.max(...levelsAtCorners) - Math.min(...levelsAtCorners) > 0.65)
        continue;
      if (!g.boundingBox) g.computeBoundingBox();
      const bounds = g.boundingBox!,
        size = bounds.getSize(new T.Vector3());
      const shift = (bounds.getCenter(new T.Vector3()).z * depth) / size.z;
      if (!groups.has(key)) groups.set(key, []);
      for(let col=0;col<columns;col++)for(let row=0;row<rows;row++){
      const lateral=(col-(columns-1)/2)*width
      const forward=((rows-1)/2-row)*depth-shift
      groups
        .get(key)!
        .push([
          x + nx*forward + nz*lateral,
          levels[id].level + 0.1,
          z + nz*forward - nx*lateral,
          width / size.x,
          1,
          depth / size.z,
          "#ffffff",
          Math.atan2(nx, nz),
        ]);
      }
      fitted.add(id);
    }
    return Array.from(groups, ([key, items]) =>
      instances(items, kit.get(key)!, assetMaterial, true),
    );
  }
  function shell(walls: World["walls"]) {
    const parts = walls.map(({ shape, id, height }) => {
      const g = new T.ExtrudeGeometry(outline(shape), {
        depth: height,
        bevelEnabled: false,
      }).rotateX(-Math.PI / 2);
      const colors = new Float32Array(g.attributes.position.count * 3),
        c = new T.Color(
          [
            "#e29769",
            "#6bb3bd",
            "#dfbf78",
            "#e4d7c0",
            "#a3b89d",
            "#5487a0",
            "#e6a599",
            "#e3d5c5",
            "#8cafa5",
            "#e9bc94",
            "#b9adc1",
          ][(id * 7 + Math.floor(id / 11)) % 11],
        );
      const pos = g.attributes.position;
      for (let i = 0; i < pos.count; i++)
        pos.setY(
          i,
          pos.getY(i) < 0.1
            ? levels[id].base
            : (fitted.has(id) ? 0.11 : height) + levels[id].level,
        );
      g.computeVertexNormals();
      for (let i = 0; i < colors.length / 3; i++) c.toArray(colors, i * 3);
      g.setAttribute("color", new T.BufferAttribute(colors, 3));
      return g;
    });
    const mesh = new T.Mesh(mergeGeometries(parts), plaster);
    parts.forEach((p) => p.dispose());
    mesh.castShadow = mesh.receiveShadow = true;
    return mesh;
  }
  function details(walls: World["walls"], origin: XZ, high: boolean) {
    const items: Box[] = [];
    for (const { shape, id, height } of walls) {
      if (fitted.has(id)) continue;
      const ring = shape[0],
        sign = Math.sign(
          ring
            .slice(1)
            .reduce((s, p, i) => s + ring[i].x * p.z - ring[i].z * p.x, 0),
        );
      const accent = ["#15635f", "#b05439", "#37627c", "#d8953a", "#644f48"][
        id % 5
      ];
      for (let i = 1; i < ring.length; i++) {
        const a = ring[i - 1],
          b = ring[i],
          l = dist(a, b);
        if (
          l < 2.3 ||
          dist(origin, projection(origin, a, b)) > (high ? 65 : 39)
        )
          continue;
        const dx = (b.x - a.x) / l,
          dz = (b.z - a.z) / l,
          angle = Math.atan2(-dz, dx);
        const put = (
          u: number,
          y: number,
          width: number,
          h: number,
          d: number,
          color: string,
          off = 0,
        ) =>
          items.push([
            a.x + dx * u + sign * dz * off,
            y +
              (y < 2.8 ? grade(a.x + dx * u, a.z + dz * u) : levels[id].level),
            a.z + dz * u - sign * dx * off,
            width,
            h,
            d,
            color,
            angle,
          ]);
        put(l / 2, height, l, 0.23, 0.32, id % 2 ? "#b05e42" : "#ede1cc");
        if (
          id % 3 === 1 &&
          l > 3 &&
          height > 5 &&
          !furnitureKit?.fronts.has(id + "-" + i)
        ) {
          put(l / 2, 3.05, l, 0.16, 0.88, "#f3e2c2", 0.31);
          put(l / 2, 3.92, l, 0.065, 0.065, "#34424a", 0.72);
          for (let rail = 0.15; rail < l; rail += 0.43)
            put(rail, 3.52, 0.034, 0.82, 0.034, "#34424a", 0.72);
        }

        if (
          high &&
          l > 4 &&
          id % 5 === 2 &&
          !furnitureKit?.fronts.has(id + "-" + i)
        ) {
          put(l / 2, 5.87, l, 0.2, 0.36, accent, 0.12);
          for (const side of [-1, 1])
            put(
              l / 2 + side * (l / 2 - 0.14),
              3,
              0.19,
              6,
              0.16,
              "#e9dbbe",
              0.05,
            );
        }
        const n = Math.max(1, Math.floor(l / (2.55 + (id % 4) * 0.24))),
          span = l / n;
        for (let j = 0; j < n; j++) {
          const u = span * (j + 0.5);
          put(u, 0.22, span, 0.55, 0.11, "#716e64");
          for (let k = 0; k < Math.min(5, Math.floor(height / 2.8)); k++) {
            if (!k && furnitureKit?.fronts.has(id + "-" + i)) continue;
            const y = 2.9 * k,
              garage = !k && j === 0,
              shop = !k && id % 4 === 0;
            if (!k && j === 1 && id % 3 !== 0) {
              put(u, 1.26, 1.17, 2.36, 0.14, "#f6ebd5");
              put(u, 1.25, 1, 2.28, 0.17, "#72452f");
              put(u + 0.34, 1.22, 0.055, 0.42, 0.22, "#efc177");
              put(u, 2.55, 1.55, 0.09, 0.83, accent, 0.33);
            } else if (garage || shop) {
              put(
                u,
                1.3,
                span - 0.23,
                2.35,
                0.12,
                shop ? "#244656" : "#434e52",
              );
              if (!shop)
                for (let q = 0; q < 9; q++)
                  put(
                    u,
                    0.34 + 0.244 * q,
                    span - 0.29,
                    0.207,
                    0.14,
                    id % 2 ? "#87928f" : "#795749",
                  );
              else put(u, 1.34, 0.07, 2.38, 0.18, "#e8e2cc");
              put(
                u,
                2.64,
                span,
                0.18,
                shop ? 1.25 : 0.57,
                accent,
                shop ? 0.49 : 0.15,
              );
              if (shop) put(u, 2.51, span, 0.25, 0.09, accent, 1.07);
            } else {
              put(u, y + 1.58, 1.56, 1.47, 0.14, "#eee8d9");
              put(
                u,
                y + 1.58,
                1.36,
                1.27,
                0.16,
                id % 2 ? "#406073" : "#314655",
              );
              put(u, y + 1.58, 0.055, 1.27, 0.19, "#eadbc1");
              put(u, y + 0.84, 1.66, 0.1, 0.32, accent);
            }
          }
        }
      }
    }
    return instances(items, box, mat, true);
  }
  const vegetation: T.InstancedMesh[] = [];
  function updateVegetation(p: XZ, high: boolean) {
    for (const m of vegetation) {
      scene.remove(m);
      m.dispose();
    }
    vegetation.length = 0;
    const near: Box[] = [],
      bloom: Box[] = [],
      far: Box[] = [],
      wood: Box[] = [];
    const ipe = kit?.get("ArvoreIpe");
    for (const item of detailedTrees) {
      const [x, y, z, s] = item,
        d = dist(p, { x, z });
      if (d > 104) continue;
      if (d < (high ? 30 : 21)) {
        (ipe && y === 0 ? bloom : near).push(item);
      } else {
        far.push([x, y + 4 * s, z, 4 * s, 3.5 * s, 4 * s, "#497b46"]);
        wood.push([x, y + 1.5 * s, z, 0.2, 3 * s, 0.2, "#684d36"]);
      }
    }
    function batch(
      items: Box[],
      geometry?: T.BufferGeometry,
      material = assetMaterial,
    ) {
      if (!geometry || !items.length) return;
      const mesh = instances(items, geometry, material);
      vegetation.push(mesh);
      scene.add(mesh);
    }
    batch(near, proTree);
    batch(bloom, ipe);
    batch(far, leaf, mat);
    batch(wood, box, mat);
    batch(
      flowers.filter(([x, , z]) => dist(p, { x, z }) < 30),
      proFlower,
    );
  }
  function update(p: XZ, high: boolean) {
    updateVegetation(p, high);
    furnitureKit?.update(p);
    for (const floor of floors) floor(p);
    for (const tile of furniture.values()) {
      const d = dist(p, tile);
      if (d < 116 && !tile.active) {
        tile.active = [
          instances(tile.boxes, box, mat),
          instances(tile.trees, leaf, mat),
        ];
        scene.add(...tile.active);
      }
      if (d > 130 && tile.active) {
        scene.remove(...tile.active);
        tile.active.forEach((mesh) => mesh.dispose());
        tile.active = undefined;
      }
    }
    for (const s of sectors.values()) {
      const d = dist(s, p);
      if (d < (high ? 166 : 130) && !s.shell) {
        s.models = models(s.walls);
        if (s.models.length) scene.add(...s.models);
        s.shell = shell(s.walls);
        scene.add(s.shell);
      }
      if (d > (high ? 184 : 149) && s.shell) {
        for (const m of s.models ?? []) {
          scene.remove(m);
          m.dispose();
        }
        s.models = undefined;
        scene.remove(s.shell);
        s.shell.geometry.dispose();
        s.shell = undefined;
      }
      const range = high ? 98 : 72;
      if (
        s.detail &&
        s.origin &&
        (dist(p, s.origin) > 18 || high !== s.quality)
      ) {
        scene.remove(s.detail);
        s.detail.dispose();
        s.detail = undefined;
      }
      if (d < range && !s.detail) {
        s.origin = p;
        s.quality = high;
        s.detail = details(s.walls, p, high);
        scene.add(s.detail);
      }
      if (d > range + 12 && s.detail) {
        scene.remove(s.detail);
        s.detail.dispose();
        s.detail = undefined;
      }
    }
  }
  const cars = traffic(scene, segments, w, signals),
    people = strollers(scene, segments, w);
  return {
    update,
    release: () => {
      live = false;
      loader.dispose();
      plaster.map?.dispose();
      plaster.dispose();
    },
    shops: furnitureKit?.shops,
    animate: (p: XZ, t: number) => {
      w.movers.length = 0;
      people(p, t);
      cars(p, t);
    },
  };
}
