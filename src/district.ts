import { staticVisibility } from "./street-visibility";
import { referenceSeed, tower, section } from "./baptistone";
import gardens from "./gardens.json";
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
    const u = i/4;
    const noise = Math.sin(u*12.9898)*43758.5453;
    const v = 192 + 60*(noise-Math.floor(noise));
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
type Box = [number, number, number, number, number, number, string, number?, number?];
function instances(
  items: Box[],
  geo: T.BufferGeometry,
  material: T.Material,
  absolute = false,
) {
  const mesh = new T.InstancedMesh(geo, material, items.length),
    obj = new T.Object3D();
  items.forEach(([x, y, z, w, h, d, color, a = 0, slope = 0], i) => {
    obj.position.set(x, absolute ? y : y + grade(x, z), z);
    if (!absolute && y < 0.1) {
      const right = grade(x + 0.5, z) - grade(x - 0.5, z),
        down = grade(x, z + 0.5) - grade(x, z - 0.5);
      obj.quaternion.setFromUnitVectors(
        new T.Vector3(0, 1, 0),
        new T.Vector3(-right, 1, -down).normalize(),
      );
      obj.rotateY(a);
    } else obj.rotation.set(0, a, slope, "YXZ");

    obj.scale.set(w, h, d);
    obj.updateMatrix();
    mesh.setMatrixAt(i, obj.matrix);
    mesh.setColorAt(i, new T.Color(color));
  });
  mesh.castShadow = mesh.receiveShadow = true;
  staticVisibility(mesh);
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
    leaf = new T.IcosahedronGeometry(0.5, 0),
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
  const reliefMaps = new Map<T.MeshStandardMaterial,T.Texture>();
  const finish = (key: string, tile: boolean) => {
    const mat = new T.MeshStandardMaterial({
      map: grain(tile),
      roughness: 0.92,
    });
    // Use a separate linear height map for joints and fine grain.
    const relief = grain(tile);
    relief.colorSpace = T.NoColorSpace;
    relief.repeat.setScalar(tile ? .72 : .48);
    reliefMaps.set(mat,relief);
    mat.bumpScale = tile ? .021 : .012;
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
      new T.MeshStandardMaterial({ color: 0x989475, map: grain(false) }),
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
          color: new T.Color(elevated ? 0xf2eee6 : 0xf6faff),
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
  const proTree = kit?.get("Copa0") ?? kit?.get("ArvoreOiti");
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
  }
  // Place after kit furniture, skipping covered entrances and the promenade.
  for (const [x,z,size,park] of gardens) {
    if (w.blocked({x,z},.65) || w.floor({x,z})) continue;
    w.props.push({p:{x,z},r:.17});
    const rotation = x * 1.7 + z;
    const tint = Math.sin(rotation)>0 ? "#f2ffeb" : "#fff0d3";
    if (proTree) detailedTrees.push([x,0,z,size,size,size,tint,rotation]);
    else {
      boxes.push([x,size*1.55,z,.22,size*3.1,.22,"#665143"]);
      leaves.push([x,size*3.65,z,3.6*size,3.3*size,3.2*size,"#637c48"]);
    }
    if (park && proFlower && Math.sin(rotation)>.65) {
      const q = {x:x+1.75,z};
      if (parks.features.some(f=>booleanPointInPolygon(geo(q),f.geometry as Polygon)) &&
          !w.blocked(q,1) && !w.floor(q)) {
        flowers.push([q.x,0,q.z,1,1,1,"#ffffff",rotation]);
        w.props.push({p:q,r:.95});
      }
    }
    if (Math.cos(rotation)>.18) {
      for (let j=0;j<5;j++) {
        const angle = rotation + j*2.4;
        const q = {x:x+Math.cos(angle)*.52,z:z+Math.sin(angle)*.52};
        if (!w.floor(q) && !w.blocked(q,.13))
          leaves.push([q.x,.17,q.z,.72,.38+.19*Math.cos(j),.65,j%2?"#586b3f":"#738456",angle]);
      }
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
  for (const [index, { a, b, width, walk, name }] of segments.entries()) {
    const len = dist(a, b),
      dx = (b.x - a.x) / len,
      dz = (b.z - a.z) / len;
    const pilot = name === "Rua Alexandre Baptistone";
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
            pilot ? "#dfdfd4" : "#f4ce70",
            Math.atan2(-dz, dx),
          ]);
      }
    if (!walk) continue;
    // Align scored paving and the drainage channel to the mapped street axis.
    // Skip junctions and gaps in the sidewalk mesh. Dimensions are illustrative.
    if (pilot) {
      const angle=Math.atan2(-dz,dx);
      for(let j=1; j<len-1; j+=1.5) for(const side of [-1,1]) {
        const at=(offset:number)=>({
          x:a.x+j*dx-side*dz*(width/2+offset),
          z:a.z+j*dz+side*dx*(width/2+offset),
        });
        const q=at(walk/2), edge=at(-.14);
        if(dist(q,section)>115 || !w.floor(q) || w.floor(edge) ||
           !w.floor(at(.1)) || !w.floor(at(walk-.1))) continue;
        boxes.push([q.x,.154,q.z,.026,.014,walk-.08,"#948d80",angle],
          [edge.x,.005,edge.z,1.485,.012,.26,"#767573",angle]);
        const curb=at(.075);
        boxes.push([curb.x,.143,curb.z,1.48,.038,.146,"#c3baaa",angle]);
      }
    }
    // Parked cars are decorative. Only use long stretches clear of crossings and junctions.
    if (width >= 6 && len > 31) {
      const side = pilot ? -1 : index % 2 ? 1 : -1,
        angle = Math.atan2(-dz, dx);
      for (let j = 14; j < len - 9; j += pilot ? 21 : 39) {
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
    if (pilot && len > 32) {
      const angle=Math.atan2(-dz,dx), offset=width/2+.48;
      let last: XZ | undefined;
      for(let u=7;u<len-4;u+=24){
        const x=a.x+dx*u-dz*offset,z=a.z+dz*u+dx*offset;
        if (!w.floor({x,z}) || w.blocked({x,z},.23)) { last=undefined; continue }
        w.props.push({p:{x,z},r:.13});
        boxes.push([x,3.8,z,.18,7.6,.18,"#867f73"],[x,7.32,z,.14,.11,1.65,"#4e4945",angle]);
        if(last) for(const h of [5.3,5.55,7.4]){
          // Short straight pieces approximate cable sag across the span.
          for(let j=0;j<6;j++){
            const t=(j+.5)/6;
            const cx=last.x+dx*t*24, cz=last.z+dz*t*24;
            const elevation=(v:number)=>grade(last!.x,last!.z)*(1-v)+grade(x,z)*v+h-.28*Math.sin(Math.PI*v);
            const y0=elevation(j/6),y1=elevation((j+1)/6);
            boxes.push([cx,(y0+y1)/2-grade(cx,cz),cz,
              Math.hypot(4,y1-y0)+.02,.034,.034,"#333538",angle,Math.atan2(y1-y0,4)]);
          }
        }
        last={x,z};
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
        if (!pilot && j + 14 < len - 7) {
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
          detailedTrees.push([x, 0.15, z, 0.74, 0.86, 0.74, "#fff5ec", index]);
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
    let px = x + (s ? (s.b.z - s.a.z) * shift : 0),
      pz = z - (s ? (s.b.x - s.a.x) * shift : 0);
    if (s && shift && !w.floor({x:px,z:pz})) {
      const len = dist(s.a,s.b), dx=(s.b.x-s.a.x)/len, dz=(s.b.z-s.a.z)/len;
      // Keep the mapped junction as the traffic trigger. Only move the prop.
      search: for (const u of [4,5,6,7,8]) for (const side of [1,-1]) {
        const q={x:px+dx*u*side,z:pz+dz*u*side};
        if (w.floor(q) && !w.blocked(q,.22)) {
          px=q.x; pz=q.z;
          break search;
        }
      }
    }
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
      extent: number;
      walls: World["walls"];
      shell?: T.Mesh;
      models?: T.InstancedMesh[];
      detail?: T.InstancedMesh[];
      origin?: XZ;
      quality?: boolean;
    }
  >();
  for (const wall of w.walls) {
    const p = wall.shape[0][0],
      x = 80 * Math.floor(p.x / 80) + 40,
      z = 80 * Math.floor(p.z / 80) + 40,
      k = x + "," + z;
    if (!sectors.has(k)) sectors.set(k, { x, z, extent: 0, walls: [] });
    const sector = sectors.get(k)!;
    for (const vertex of wall.shape[0]) sector.extent = Math.max(sector.extent, dist(vertex,sector));
    sector.walls.push(wall);
  }
  // One level per building keeps roof edges, sills and railings together on sloping lots.
  const levels = w.walls.map(({ shape }) => {
    const values = shape[0].map((v) => grade(v.x, v.z));
    return {
      level: values.reduce((a, b) => a + b, 0) / values.length,
      base: Math.min(...values) - 0.7,
    };
  });
  const podium = w.walls.find(a=>a.seed===referenceSeed);
  if (podium) {
    const {x,z,w:width,d, height}=tower;
    const base=levels[podium.id].level;
    const mass: Box[] = [[x,base+height/2+2.9,z,width,height-5.8,d,"#dfd7c5"],
      [x,base+height+.15,z,width+.3,.3,d+.3,"#a6a093"],
      [x,base+height+1,z,5,2,6,"#c0bcb2"]];
    for (let y=7.65;y<height;y+=3) {
      for(const side of [-1,1]){
        for(const u of [-5.7,-2.8,0,2.8,5.7]){
          mass.push([x+side*width/2,base+y,z+u,.16,1.32,1.51,"#52626a"]);
          mass.push([x+u,base+y,z+side*d/2,1.53,1.32,.16,"#56646a"]);
        }
        mass.push([x,base+y-1.3,z+side*d/2,width,.12,.2,"#f0ead9"]);
      }
    }
    scene.add(instances(mass,box,mat,true));
  }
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
    const parts = walls.map(({ shape, id, height, color, roof }) => {
      const g = new T.ExtrudeGeometry(outline(shape), {
        depth: height,
        bevelEnabled: false,
      }).rotateX(-Math.PI / 2);
      const colors = new Float32Array(g.attributes.position.count * 3),
        c = new T.Color(color), cap = new T.Color(roof);
      const pos = g.attributes.position;
      for (let i = 0; i < pos.count; i++)
        pos.setY(
          i,
          pos.getY(i) < 0.1
            ? levels[id].base
            : (fitted.has(id) ? 0.11 : height) + levels[id].level,
        );
      g.computeVertexNormals();
      for (let i = 0; i < pos.count; i++) {
        const upper = pos.getY(i) > levels[id].level;
        const top = g.attributes.normal.getY(i) > .85;
        (top ? cap : c).toArray(colors, i*3);
        if (!upper) for (let j=0;j<3;j++) colors[i*3+j] *= .56;
      }
      g.setAttribute("color", new T.BufferAttribute(colors, 3));
      return g;
    });
    const mesh = new T.Mesh(mergeGeometries(parts), plaster);
    parts.forEach((p) => p.dispose());
    mesh.castShadow = mesh.receiveShadow = true;
    return mesh;
  }
  // Use local metre coordinates for fine stucco grain and smoother reflective glazing.
  const facadeMaterial = assetMaterial.clone();
  facadeMaterial.onBeforeCompile = shader => {
    shader.vertexShader = "varying vec3 localPoint;\n" + shader.vertexShader.replace(
      "#include <begin_vertex>", "#include <begin_vertex>\nlocalPoint = position;");
    shader.fragmentShader = "varying vec3 localPoint;\n" + shader.fragmentShader.replace(
      "#include <roughnessmap_fragment>", `#include <roughnessmap_fragment>
       float glass = step(diffuseColor.r*1.65, diffuseColor.b);
       float grain = fract(dot(floor(localPoint*120.),vec3(.313,.723,.291)));
       diffuseColor.rgb *= mix(.94+.12*grain, .9+.21*smoothstep(-.5,.7,localPoint.y), glass);
       roughnessFactor = mix(.82,.26,glass);`);
  };
  const pilotRoads = segments.filter(s => s.name === "Rua Alexandre Baptistone");
  const modules = ["Portal0","Portal1","Portal2","JanelaJardim"];
  const hasPilot = modules.every(key => kit?.has(key));
  function details(walls: World["walls"], origin: XZ, high: boolean) {
    const groups: Box[][] = modules.map(() => []);
    const items: Box[] = [];
    for (const { shape, id, height, seed, roof } of walls) {
      if (fitted.has(id)) continue;
      const ring = shape[0],
        sign = Math.sign(
          ring
            .slice(1)
            .reduce((s, p, i) => s + ring[i].x * p.z - ring[i].z * p.x, 0),
        );
      const accent = ["#4c655d","#924e38","#4f6370","#a88654","#554e48"][seed%5];
      const trim = ["#eee6d8","#465052","#dfd8c9"][seed%3];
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
        const front = furnitureKit?.fronts.has(id + "-" + i);
        const industrial = l > 21 && !front;
        // Fit the street-facing edge only. Keep mapped storefronts and original lots.
        const mid = {x:a.x+dx*l/2,z:a.z+dz*l/2};
        const nx = sign*dz, nz = -sign*dx;
        if (hasPilot && !front && l >= 4 && height >= 2.9 && dist(mid,section)<114 && dist(origin,mid)<(high?62:29) &&
          pilotRoads.some(s => {
            const q = projection(mid,s.a,s.b), d = dist(mid,q);
            return d > s.width/2+.6 && d < 16 &&
              (q.x-mid.x)*nx + (q.z-mid.z)*nz > .85*d;
          })) {
          const count=Math.max(1,Math.round(l/5)), span=l/count;
          for(let j=0;j<count;j++){
            const u=span*(j+.5), x=a.x+dx*u, z=a.z+dz*u;
            const base=grade(x,z), rotation=Math.atan2(nx,nz);
            const variant=(seed+j+Math.floor(j/3))%3;
            const tint=["#fffaf5","#efe7dc","#f1f8fa","#ffebd8"][(seed+j)%4];
            groups[variant].push([x,base,z,span/5,1,1,tint,rotation]);
            for(let y=4.22; y<height-.92; y+=3){
              groups[3].push([x,levels[id].level+y,z,Math.min(1.15,span/4),1,1,tint,rotation]);
            }
            put(span*j+.1,height/2,.18,height,.18,trim,.06);
          }
          put(l/2,height-.08,l,.21,.42,roof,.08);
          continue;
        }
        if (seed===referenceSeed && !front && l>4 && sign*dz>.45) {
          const gates=Math.ceil(l/5.5),span=l/gates;
          for(let j=0;j<gates;j++){
            const u=(j+.5)*span;
            put(u,1.4,span,2.86,.22,["#b17a73","#839681","#d4c5b0"][j%3],.05);
            put(u,1.27,span-.42,2.5,.19,"#373d3a",.11);
            for(let k=.32;k<span-.25;k+=.185) put(j*span+k,1.27,.061,2.45,.06,"#928e83",.24);
            put(u,2.84,span,.13,.57,"#e4d6bf",.19);
          }
          put(l/2,height-.1,l,.19,.27,roof);
          continue;
        }
        // Avoid spending the near-detail budget on walls facing away from the viewer.
        if ((origin.x-a.x)*dz*sign - (origin.z-a.z)*dx*sign < -18) continue;
        put(l / 2, height, l, 0.23, 0.32, roof);
        if (
          seed % 3 === 1 && l < 15 &&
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
          height >= 6 && l > 4 &&
          seed % 5 === 2 &&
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
        put(l/2,height-.23,l,.11,.19,"#675e54",.045);
        if (industrial) {
          // Long blind spans get service bays and clerestories.
          const bays = Math.ceil(l/6);
          for(let j=0;j<bays;j++){
            const span=l/bays,u=span*(j+.5);
            put(span*j+.14,height/2,.24,height,.26,"#bcb9ae",.09);
            if(height>4){
              put(u,height-1.2,span-.65,.93,.14,"#49616b",.05);
              put(u,height-1.2,span-.59,.065,.2,"#c9c7bb",.09);
              for(const side of [-1,0,1]) put(u+span*.21*side,height-1.2,.055,.94,.21,"#cbc8b9",.1);
            }
            if(j%3===0 && height>=5){
              put(u,1.72,span-.8,3.4,.14,"#666d6e",.02);
              for(let t=0;t<(high?9:0);t++) put(u,.23+t*.37,span-.86,.032,.17,"#464e50",.04);
              put(u,3.55,span-.4,.14,1.1,accent,.42);
            } else put(u,.48,span,.98,.12,"#938d81");
          }
          continue;
        }
        if(l>4 && !front){
          put(.23,height/2,.098,height,.095,"#736e65",.12);
          for(let k=1;k<height;k+=2.4) put(.23,k,.15,.055,.15,trim,.12);
        }
        const n = Math.max(1, Math.floor(l / (2.55 + (seed % 4) * 0.35))),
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
              const pane = (seed+j*7+k)%5;
              put(u, y + 1.58, 1.56, 1.47, 0.14, trim);
              put(
                u,
                y + 1.58,
                1.36,
                1.27,
                0.16,
                ["#4b6269","#687c80","#3d5059","#667075","#4e615f"][pane],
              );
              put(u, y + 1.58, 0.055, 1.27, 0.19, "#eadbc1");
              put(u, y + 0.84, 1.66, 0.1, 0.32, accent);
              put(u,y+2.16,1.4,.13,.17,"#33444b",.015);
              if(pane===1 || pane===3){
                put(u,y+1.91,1.36,.59,.05,"#d4cab6",.112);
                put(u,y+1.62,1.39,.046,.08,trim,.12);
              } else if (pane===2 && k>0 && l>4) {
                put(u,y+.8,1.85,.32,.43,"#a36d52",.20);
                for (const j of [-1,0,1]) put(u+j*.51,y+1.04,.55,.26,.32,j?"#526e42":"#778950",.23);
              } else if (!k) {
                for(let bar=-3;bar<=3;bar++) put(u+bar*.195,y+1.58,.023,1.34,.038,"#414a49",.128);
              }
            }
          }
        }
      }
    }
    const batches = items.length ? [instances(items, box, mat, true)] : [];
    groups.forEach((rows,i) => {
      if (rows.length) batches.push(instances(rows,kit!.get(modules[i])!,facadeMaterial,true));
    });
    return batches;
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
    const ipe = kit?.get("Copa1") ?? kit?.get("ArvoreIpe");
    for (const item of detailedTrees) {
      const [x, y, z, s] = item,
        d = dist(p, { x, z });
      if (d > (high ? 104 : 74)) continue;
      if (d < (high ? 32 : 15)) {
        (ipe && Math.sin(x + z) > .46 ? bloom : near).push(item);
      } else {
        for (let j=0;j<(high || d<50 ? 3 : 1);j++) {
          const angle=x+2.4*j;
          far.push([x+Math.cos(angle)*s*.83, y+(3.55+.57*j)*s, z+Math.sin(angle)*s*.83,
            2.7*s,2.8*s,2.6*s,["#405d3c","#617a46","#728954"][j],angle]);
        }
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
    for (const [material,relief] of reliefMaps) {
      const target=high ? relief : null;
      if (material.bumpMap !== target) {
        material.bumpMap = target;
        material.needsUpdate = true;
      }
    }
    updateVegetation(p, high);
    furnitureKit?.update(p);
    for (const floor of floors) floor(p);
    for (const tile of furniture.values()) {
      const d = dist(p, tile);
      if (d < (high ? 116 : 92) && !tile.active) {
        tile.active = [
          instances(tile.boxes, box, mat),
          instances(tile.trees, leaf, mat),
        ];
        scene.add(...tile.active);
      }
      if (d > (high ? 130 : 105) && tile.active) {
        scene.remove(...tile.active);
        tile.active.forEach((mesh) => mesh.dispose());
        tile.active = undefined;
      }
    }
    for (const s of sectors.values()) {
      const d = Math.max(0, dist(s, p) - s.extent);
      if (d < (high ? 125 : 92) && !s.shell) {
        s.models = models(s.walls);
        if (s.models.length) scene.add(...s.models);
        s.shell = shell(s.walls);
        scene.add(s.shell);
      }
      if (d > (high ? 145 : 106) && s.shell) {
        for (const m of s.models ?? []) {
          scene.remove(m);
          m.dispose();
        }
        s.models = undefined;
        scene.remove(s.shell);
        s.shell.geometry.dispose();
        s.shell = undefined;
      }
      const range = high ? 65 : 39;
      if (
        s.detail &&
        s.origin &&
        (dist(p, s.origin) > 18 || high !== s.quality)
      ) {
        scene.remove(...s.detail);
        s.detail.forEach(m=>m.dispose());
        s.detail = undefined;
      }
      if (d < range && !s.detail) {
        s.origin = p;
        s.quality = high;
        s.detail = details(s.walls, p, high);
        if (s.detail.length) scene.add(...s.detail);
      }
      if (d > range + 12 && s.detail) {
        scene.remove(...s.detail);
        s.detail.forEach(m=>m.dispose());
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
      for (const [material,relief] of reliefMaps) {material.bumpMap=null; relief.dispose()}
      plaster.map?.dispose();
      plaster.dispose();
      facadeMaterial.dispose();
    },
    shops: furnitureKit?.shops,
    animate: (p: XZ, t: number) => {
      w.movers.length = 0;
      people(p, t);
      cars(p, t);
    },
  };
}
