import { useEffect, useRef } from "react";
import * as T from "three";
export default function Interior({
  name,
  leave,
}: {
  name: string;
  leave: () => void;
}) {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const canvas = ref.current!,
      r = new T.WebGLRenderer({ canvas, antialias: true }),
      scene = new T.Scene(),
      cam = new T.PerspectiveCamera(68, 1, 0.05, 32);
    const box = new T.BoxGeometry(),
      mats = new Map<number, T.MeshStandardMaterial>();
    function put(
      x: number,
      y: number,
      z: number,
      w: number,
      h: number,
      d: number,
      c: number,
    ) {
      if (!mats.has(c)) mats.set(c, new T.MeshStandardMaterial({ color: c }));
      const o = new T.Mesh(box, mats.get(c));
      o.position.set(x, y, z);
      o.scale.set(w, h, d);
      scene.add(o);
    }
    scene.background = new T.Color(0xcbe4e5);
    scene.add(new T.HemisphereLight(0xfff8e9, 0xe2bf96, 2));
    const light = new T.PointLight(0xffebca, 32);
    light.position.set(0, 3, 0);
    scene.add(light);
    put(0, 0, 0, 8, 0.1, 10, 0xb88a67);
    put(0, 3.55, 0, 8, 0.1, 10, 0xeeeae1);
    for (const s of [-1, 1]) {
      put(4 * s, 1.8, 0, 0.1, 3.6, 10, 0x40746a);
      put(0, 1.8, s * 5, 8, 3.6, 0.1, 0xe6d4b5);
      for (let j = 0; j < 4; j++) {
        put(3.5 * s, 0.44 + j * 0.55, 0, 0.85, 0.08, 7, 0x654431);
        for (let i = 0; i < 19; i++)
          put(
            3.45 * s,
            0.68 + j * 0.55,
            i * 0.35 - 3.1,
            0.35,
            0.4,
            0.27,
            [0xdaa15c, 0x4b8c94, 0xf0eddd, 0xb45741][(i + j) % 4],
          );
      }
    }
    put(0, 0.59, -2.6, 4, 1.16, 1, 0x315254);
    put(0, 1.19, -2.6, 4.2, 0.09, 1.1, 0xf3d8a8);
    put(1, 1.48, -2.6, 0.65, 0.5, 0.12, 0x254053);
    for (let i = -1; i <= 1; i++)
      put(i * 2, 3.46, 0, 1.4, 0.11, 0.45, 0xfffbe8);
    cam.position.set(0, 1.62, 3.6);
    cam.rotation.order = "YXZ";
    const draw = () => r.render(scene, cam);
    const resize = new ResizeObserver(() => {
      const w = canvas.clientWidth,
        h = canvas.clientHeight || 1;
      r.setSize(w, h, false);
      cam.aspect = w / h;
      cam.updateProjectionMatrix();
      draw();
    });
    resize.observe(canvas);
    canvas.onpointerdown = (e) => canvas.setPointerCapture(e.pointerId);
    canvas.onpointermove = (e) => {
      if (canvas.hasPointerCapture(e.pointerId)) {
        cam.rotation.y -= e.movementX * 0.006;
        cam.rotation.x = T.MathUtils.clamp(
          cam.rotation.x - e.movementY * 0.006,
          -0.85,
          0.85,
        );
        draw();
      }
    };
    canvas.onkeydown = (e) => {
      const k = e.key.toLowerCase();
      cam.translateZ(k === "w" ? -0.2 : k === "s" ? 0.2 : 0);
      cam.translateX(k === "a" ? -0.2 : k === "d" ? 0.2 : 0);
      cam.position.clamp(
        new T.Vector3(-2.65, 1.62, -1.55),
        new T.Vector3(2.65, 1.62, 4.5),
      );
      draw();
    };
    canvas.focus();
    return () => {
      resize.disconnect();
      box.dispose();
      mats.forEach((m) => m.dispose());
      r.dispose();
    };
  }, []);
  return (
    <div
      style={{
        position: "fixed",
        inset: 0,
        zIndex: 100,
        background: "#132d37",
      }}
    >
      <canvas
        ref={ref}
        tabIndex={0}
        style={{ width: "100%", height: "100%", touchAction: "none" }}
      />
      <div className="tour-top">
        <button onClick={leave}>← Sair da loja</button>
        <span style={{ color: "white", background: "#15313a", padding: 10 }}>
          {name} · Interior ilustrativo · WASD e arraste
        </span>
      </div>
    </div>
  );
}
