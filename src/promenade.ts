import { atmosphere } from "./atmosphere";
import type { Kit } from "./street-kit";
import { grade, surface } from "./elevation";
import { streetVisibility } from "./street-visibility";
import * as T from "three";
import { avatar } from "./avatar";
import { district } from "./district";
import {
  boom,
  dist,
  geo,
  local,
  slide,
  world,
  type Land,
  type XZ,
} from "./walk-world";
import type { SceneData } from "./urban-scene";
import type { Place } from "./places";
import type { Position2 } from "./navigation";
import type { StreetGraph } from "./neighborhood";
export type Pose = { position: Position2; yaw: number; placeId?: Place["id"] };
export const spawn: Pose = { position: [-46.8043323, -23.5274567], yaw: 1.68 };
export type Report = Pose & {
  street: string;
  fps: number;
  calls: number;
  triangles: number;
  memory: number;
  speed: number;
};
export function start(
  canvas: HTMLCanvasElement,
  data: SceneData,
  land: Land,
  places: Place[],
  graph: StreetGraph,
  initial: Pose,
  report: (r: Report) => void,
  kit: Kit | null,
) {
  const w = world(data.buildings, land);
  const renderer = new T.WebGLRenderer({
    canvas,
    antialias: innerWidth <= 1280,
    powerPreference: "high-performance",
  });
  renderer.toneMapping = T.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.08;
  renderer.shadowMap.type = T.PCFShadowMap;
  renderer.shadowMap.autoUpdate = false;
  const visibility = streetVisibility();
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera(60, 1, 0.035, 220);
  const sky = document.createElement("canvas");
  sky.width = 4;
  sky.height = 256;
  const context = sky.getContext("2d")!,
    gradient = context.createLinearGradient(0, 0, 0, 256);
  gradient.addColorStop(0, "#6ba6d6");
  gradient.addColorStop(0.28, "#d4e2e7");
  gradient.addColorStop(1, "#d4e2e7");
  context.fillStyle = gradient;
  context.fillRect(0, 0, 4, 256);
  const background = new T.CanvasTexture(sky);
  background.colorSpace = T.SRGBColorSpace;
  scene.background = background;
  scene.fog = new T.FogExp2(0xd4e2e7, 0.014);
  const sun = new T.DirectionalLight(0xffedd6, 2.55);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  Object.assign(sun.shadow.camera, {
    left: -24,
    right: 24,
    bottom: -24,
    top: 24,
    near: 1,
    far: 110,
  });
  sun.shadow.normalBias = 0.025;
  sun.shadow.bias = -0.00022;
  scene.add(new T.HemisphereLight(0xe4f3ff, 0xc5ac98, 1.7), sun, sun.target);
  const { update, animate, shops, release } = district(
      scene,
      data,
      land,
      w,
      places,
      kit,
      renderer,
    ),
    character = avatar();
  scene.add(character.root);
  const shadow = new T.Mesh(
    new T.CircleGeometry(0.39, 24),
    new T.MeshBasicMaterial({
      color: 0x192025,
      opacity: 0.26,
      transparent: true,
    }),
  );
  shadow.rotation.x = -Math.PI / 2;
  shadow.scale.y = 0.63;
  scene.add(shadow);
  const nodes = Array.from(graph.values(), (n) => ({
    ...local(n.position),
    name: n.name,
  }));
  function safe(q: XZ) {
    if (!w.blocked(q)) return q;
    const candidate = nodes
      .slice()
      .sort((a, b) => dist(q, a) - dist(q, b))
      .find((n) => !w.blocked(n));
    if (!candidate) throw Error("Sem área livre para iniciar.");
    return candidate;
  }
  function arrival(origin: XZ, angle: number) {
    // Try nearby positions on the same road to keep the camera clear of cars and poles.
    for (const step of [0, 1, -1, 2, -2, 3, -3, 4, -4]) {
      const v = {
        x: origin.x + Math.cos(angle) * step,
        z: origin.z + Math.sin(angle) * step,
      };
      const bearing = angle - Math.atan2(step, 9);
      if (!w.blocked(v) && !w.floor(v) && boom(w, v, bearing) > 3.6)
        return { v, bearing };
    }
    return { v: origin, bearing: angle };
  }
  const origin = safe(local(initial.position));
  const front = initial.placeId && shops?.get(initial.placeId);
  const startPose = initial.placeId
    ? arrival(
        origin,
        front
          ? Math.atan2(front.x - origin.x, origin.z - front.z)
          : initial.yaw,
      )
    : arrival(origin, initial.yaw);
  let p = startPose.v,
    yaw = startPose.bearing,
    pitch = 0.2,
    orbit = yaw,
    zoom = 4.3,
    arm = zoom,
    y = surface(p) + w.floor(p),
    vy = 0,
    vx = 0,
    vz = 0,
    high = innerWidth > 680,
    paused = false;
  character.root.rotation.y = -yaw;
  const keys = new Set<string>();
  let scale = 1;
  let economical = false;
  const resize = () => {
    const width = canvas.clientWidth,
      height = canvas.clientHeight || 1;
    renderer.setPixelRatio(scale * Math.min(devicePixelRatio, high ? 1.5 : 1));
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    renderer.shadowMap.enabled = high && scale > .65;
  };
  const observer = new ResizeObserver(resize);
  observer.observe(canvas);
  resize();
  const targetRing = new T.Mesh(
    new T.RingGeometry(0.27, 0.38, 32),
    new T.MeshBasicMaterial({ color: 0x35ffcc, side: T.DoubleSide }),
  );
  targetRing.rotation.x = -Math.PI / 2;
  targetRing.visible = false;
  scene.add(targetRing);
  let target: XZ | null = null,
    touch: { x: number; z: number } | null = null;
  function clear() {
    target = null;
    touch = null;
    targetRing.visible = false;
    keys.clear();
    vx = vz = 0;
  }
  const events = new AbortController(),
    opts = { signal: events.signal };
  window.addEventListener("blur", clear, opts);
  document.addEventListener("visibilitychange", clear, opts);
  canvas.addEventListener("blur", clear, opts);
  canvas.addEventListener("wheel", (e) => {
    if (e.ctrlKey) return;
    e.preventDefault();
    const pixels = e.deltaY * (e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? canvas.clientHeight : 1);
    zoom = T.MathUtils.clamp(zoom + pixels * .004, 2.65, 7);
  }, {...opts, passive: false});
  canvas.addEventListener(
    "keydown",
    (e) => {
      if (e.key.startsWith("Arrow")) e.preventDefault();
      keys.add(e.key.toLowerCase());
    },
    opts,
  );
  canvas.addEventListener(
    "keyup",
    (e) => keys.delete(e.key.toLowerCase()),
    opts,
  );
  let drag: { id: number; x: number; y: number } | null = null;
  canvas.addEventListener(
    "pointerdown",
    (e) => {
      canvas.focus();
      touch = { x: e.clientX, z: e.clientY };
      target = null;
      canvas.setPointerCapture(e.pointerId);
      drag = { id: e.pointerId, x: e.clientX, y: e.clientY };
    },
    opts,
  );
  canvas.addEventListener(
    "lostpointercapture",
    () => {
      drag = null;
    },
    opts,
  );
  canvas.addEventListener(
    "pointermove",
    (e) => {
      if (!drag || drag.id !== e.pointerId || paused) return;
      yaw += (e.clientX - drag.x) * 0.006;
      pitch = T.MathUtils.clamp(
        pitch + (e.clientY - drag.y) * 0.004,
        0.045,
        0.95,
      );
      drag.x = e.clientX;
      drag.y = e.clientY;
    },
    opts,
  );
  canvas.addEventListener(
    "pointerup",
    (e) => {
      if (
        !touch ||
        paused ||
        dist(touch, { x: e.clientX, z: e.clientY }) > 5 ||
        e.button !== 0
      )
        return;
      const rect = canvas.getBoundingClientRect(),
        ray = new T.Raycaster();
      ray.setFromCamera(
        new T.Vector2(
          (2 * (e.clientX - rect.left)) / rect.width - 1,
          1 - (2 * (e.clientY - rect.top)) / rect.height,
        ),
        camera,
      );
      for (let d = 0.2; d < 31; d += 0.12) {
        const v = ray.ray.at(d, new T.Vector3());
        if (v.y > surface(v) + w.floor(v)) continue;
        const l = dist(p, v);
        if (l < 0.5 || l > 25) return;
        for (let j = 0.1; j < l + 0.1; j += 0.1) {
          const r = Math.min(1, j / l);
          if (w.blocked({ x: p.x + (v.x - p.x) * r, z: p.z + (v.z - p.z) * r }))
            return;
        }
        target = { x: v.x, z: v.z };
        targetRing.position.set(v.x, surface(v) + w.floor(v) + 0.035, v.z);
        return;
      }
    },
    opts,
  );
  let last = performance.now(),
    sample = last,
    hud = 0,
    frames = 0,
    fps = 0,
    frame = 0,
    sector: XZ | undefined;
  const held = (...k: string[]) => Number(k.some((s) => keys.has(s)));
  const axis = (v = 0) => (Math.abs(v) > 0.18 ? v : 0);
  function loop(now: number) {
    frame = requestAnimationFrame(loop);
    const dt = Math.min(0.16, Math.max(0, (now - last) / 1000));
    last = now;
    if (paused || document.hidden) return;
    const pad =
      document.activeElement === canvas ? navigator.getGamepads?.()?.[0] : null;
    yaw += axis(pad?.axes[2]) * dt * 2.6;
    const ahead =
        held("w", "arrowup") - held("s", "arrowdown") - axis(pad?.axes[1]),
      side =
        held("d", "arrowright") - held("a", "arrowleft") + axis(pad?.axes[0]);
    const speed =
        (held("shift") || pad?.buttons[0]?.pressed ? 4.6 : 1.75) /
        Math.max(1, Math.hypot(side, ahead)),
      blend = 1 - Math.exp(-14 * dt);
    vx += ((ahead * Math.sin(yaw) + side * Math.cos(yaw)) * speed - vx) * blend;
    vz +=
      ((-ahead * Math.cos(yaw) + side * Math.sin(yaw)) * speed - vz) * blend;
    if (target) {
      const len = dist(p, target);
      if (ahead || side || len < 0.17) {
        target = null;
        vx = vz = 0;
      } else {
        const pace = Math.min(speed, len / Math.max(0.001, dt));
        vx = ((target.x - p.x) * pace) / len;
        vz = ((target.z - p.z) * pace) / len;
      }
    }
    targetRing.visible = !!target;
    const old = p;
    if (Math.hypot(vx, vz) > 0.001) p = slide(w, p, vx * dt, vz * dt);
    if (w.blocked(p) || y < grade(p.x, p.z) - 2) {
      p = safe(local(spawn.position));
      y = surface(p);
      clear();
    }
    const floor = surface(p) + w.floor(p);
    vy -= 9.81 * dt;
    y += vy * dt;
    if (y <= floor) {
      y = floor;
      vy = 0;
    }
    const motion = dist(old, p) / (dt || 1);
    if (target && dt > 0 && motion < 0.01) target = null;
    if (!sector || dist(sector, p) > 6) {
      update(p, high && !economical);
      sector = p;
      sun.target.position.set(p.x, floor, p.z);
      sun.position.set(p.x + 26, floor + 42, p.z - 23);
    }
    character.root.position.set(p.x, y, p.z);
    shadow.position.set(p.x, floor + 0.028, p.z);
    if (motion > 0.04) {
      const a =
        Math.atan2(old.x - p.x, old.z - p.z) - character.root.rotation.y;
      character.root.rotation.y += Math.atan2(Math.sin(a), Math.cos(a)) * blend;
    }
    const clip = character.animate(motion, dt, now / 1000) ?? "simplified";
    if (canvas.dataset.clip !== clip) canvas.dataset.clip = clip;
    orbit += (yaw - orbit) * blend;
    const limit = boom(w, p, orbit, Math.max(arm,zoom));
    arm = Math.min(limit, arm + (zoom - arm) * (1 - Math.exp(-6 * dt)));
    const d = arm * Math.cos(pitch);
    camera.position.set(
      p.x - Math.sin(orbit) * d,
      y + 1.32 + arm * Math.sin(pitch),
      p.z + Math.cos(orbit) * d,
    );
    camera.lookAt(
      p.x + Math.sin(orbit) * 0.4,
      y + 1.28,
      p.z - Math.cos(orbit) * 0.4,
    );
    character.root.visible = arm > 1.85;
    renderer.shadowMap.needsUpdate =
      renderer.shadowMap.enabled && (motion > 0.01 || frames === 0 || !sun.shadow.map);
    animate(
      p,
      matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : now / 1000,
    );
    climate.tick(now, dt, character.root.position);
    visibility(scene,camera,economical && !renderer.shadowMap.enabled);
    canvas.dataset.cameraDistance = arm.toFixed(2);
    renderer.render(scene, camera);
    frames++;
    if (now - sample >= 1000) {
      fps = Math.round((frames * 1000) / (now - sample));
      canvas.dataset.fps = String(fps);
      canvas.dataset.triangles = String(renderer.info.render.triangles);
      const target =
        fps < 24 && fps > 0
          ? Math.max(0.55, scale - 0.2)
          : fps > 52
            ? Math.min(1, scale + 0.05)
            : scale;
      if (scale !== target) {
        scale = target;
        if (economical !== scale <= 0.65) {
          economical = scale <= 0.65;
          sector = undefined;
        }
        resize();
      }
      frames = 0;
      sample = now;
    }
    if (now - hud > 250) {
      hud = now;
      let nearest = Infinity,
        street = "";
      for (const n of nodes) {
        const delta = (n.x - p.x) ** 2 + (n.z - p.z) ** 2;
        if (delta < nearest) {
          nearest = delta;
          street = n.name;
        }
      }
      report({
        position: geo(p),
        yaw: orbit,
        street,
        fps,
        speed: motion,
        calls: renderer.info.render.calls,
        triangles: renderer.info.render.triangles,
        memory: renderer.info.memory.geometries,
      });
    }
  }
  const climate = atmosphere(scene, sun, background, events.signal);
  let trail: T.Line | undefined;
  frame = requestAnimationFrame(loop);
  return {
    keys,
    environment: climate.set,
    shops,
    pose: (): Pose => ({ position: geo(p), yaw }),
    pause(v: boolean) {
      paused = v;
      clear();
      sample = performance.now();
      frames = 0;
      if (!v) canvas.focus();
    },
    quality(v: boolean) {
      high = v;
      resize();
      sector = undefined;
    },
    go(position: Position2, angle: number) {
      const landing = arrival(safe(local(position)), angle);
      p = landing.v;
      yaw = orbit = landing.bearing;
      arm = zoom;
      character.root.rotation.y = -yaw;
      y = surface(p) + w.floor(p);
      vy = 0;
      clear();
    },
    path(points: Position2[]) {
      if (trail) {
        scene.remove(trail);
        trail.geometry.dispose();
        (trail.material as T.Material).dispose();
      }
      const vs = points.map((q) => {
        const { x, z } = local(q);
        return new T.Vector3(x, grade(x, z) + 0.19, z);
      });
      trail = new T.Line(
        new T.BufferGeometry().setFromPoints(vs),
        new T.LineBasicMaterial({ color: 0x00ffff }),
      );
      scene.add(trail);
    },
    dispose() {
      cancelAnimationFrame(frame);
      release();
      character.dispose();
      observer.disconnect();
      events.abort();
      const materials = new Set<T.Material>(),
        geometries = new Set<T.BufferGeometry>();
      scene.traverse((obj) => {
        if (obj instanceof T.Mesh || obj instanceof T.Line) {
          geometries.add(obj.geometry);
          (Array.isArray(obj.material) ? obj.material : [obj.material]).forEach(
            (m) => materials.add(m),
          );
          if (obj instanceof T.InstancedMesh) obj.dispose();
        }
      });
      geometries.forEach((g) => g.dispose());
      materials.forEach((m) => {
        if (m instanceof T.MeshStandardMaterial) m.bumpMap?.dispose();
        if ("map" in m && m.map instanceof T.Texture) m.map.dispose();
        m.dispose();
      });
      kit?.forEach((g) => {
        if (!geometries.has(g)) g.dispose();
      });
      background.dispose();
      sun.shadow.dispose();
      renderer.dispose();
    },
  };
}
