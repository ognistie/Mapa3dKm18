import * as T from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
export function avatar() {
  const root = new T.Group(),
    body = new T.Group();
  root.add(body);
  let alive = true;
  let mixer: T.AnimationMixer | undefined;
  let action: T.AnimationAction | undefined;
  const actions = new Map<string, T.AnimationAction>();
  new GLTFLoader().load(
    import.meta.env.BASE_URL + "models/visitor.glb",
    (gltf) => {
      if (
        !alive ||
        !["Idle", "Walk", "Run"].every((name) =>
          gltf.animations.some((c) => c.name === name),
        )
      ) {
        if (alive)
          console.warn("Animações incompletas. Personagem simplificado ativo.");
        gltf.scene.traverse((o) => {
          if (o instanceof T.Mesh) {
            o.geometry.dispose();
            (Array.isArray(o.material) ? o.material : [o.material]).forEach(
              (m) => m.dispose(),
            );
          }
        });
        return;
      }
      // Blender -Y exports facing +Z. The existing movement controller faces -Z.
      gltf.scene.rotation.y = Math.PI;
      gltf.scene.traverse((o) => {
        if (o instanceof T.Mesh) o.castShadow = true;
      });
      mixer = new T.AnimationMixer(gltf.scene);
      gltf.animations.forEach((clip) =>
        actions.set(clip.name, mixer!.clipAction(clip)),
      );
      root.add(gltf.scene);
      body.visible = false;
    },
    undefined,
    () => {
      if (alive)
        console.warn(
          "Personagem simplificado ativo. Falha ao carregar visitor.glb.",
        );
    },
  );
  function part(
    parent: T.Group,
    color: number,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    d: number,
    r = 0.04,
  ) {
    const mesh = new T.Mesh(
      new RoundedBoxGeometry(w, h, d, 1, r),
      new T.MeshStandardMaterial({ color, roughness: 0.84 }),
    );
    mesh.position.set(x, y, z);
    parent.add(mesh);
    mesh.castShadow = true;
    return mesh;
  }
  const skin = 0xaf6946,
    shirt = 0x215477,
    ink = 0x172836,
    shoe = 0xf5efd9;
  part(body, shirt, 0, 1.13, 0, 0.46, 0.59, 0.29, 0.11);
  part(body, skin, 0, 1.46, 0, 0.14, 0.2, 0.15);
  part(body, skin, 0, 1.61, -0.02, 0.27, 0.32, 0.28, 0.1);
  function oval(
    color: number,
    y: number,
    z: number,
    width: number,
    h: number,
    depth: number,
    x = 0,
  ) {
    const m = new T.Mesh(
      new T.SphereGeometry(1, 16, 10),
      new T.MeshStandardMaterial({ color, roughness: 0.8 }),
    );
    m.scale.set(width, h, depth);
    m.position.set(x, y, z);
    m.castShadow = true;
    body.add(m);
    return m;
  }
  oval(0x382626, 1.658, 0.017, 0.156, 0.16, 0.157);
  oval(0x12304a, 1.736, 0, 0.17, 0.114, 0.176);
  oval(0x142433, 1.714, -0.168, 0.158, 0.018, 0.132);
  oval(0xe8994d, 1.849, 0, 0.022, 0.012, 0.022);
  part(body, 0x101d28, 0, 1.737, 0.167, 0.15, 0.04, 0.015);
  for (const s of [-1, 1]) {
    oval(skin, 1.596, 0, 0.031, 0.053, 0.037, 0.137 * s);
    oval(ink, 1.62, -0.161, 0.014, 0.021, 0.009, 0.056 * s);
    part(body, ink, 0.053 * s, 1.657, -0.16, 0.051, 0.011, 0.009);
  }
  oval(skin, 1.581, -0.162, 0.023, 0.026, 0.025);
  oval(0x316487, 1.381, 0.088, 0.237, 0.114, 0.194);
  part(body, 0x1a293a, 0, 1.146, 0.201, 0.38, 0.478, 0.214, 0.096);
  part(body, 0xc16a2f, 0, 1.168, 0.225, 0.352, 0.413, 0.198, 0.084);
  part(body, 0x944a2b, 0, 1.084, 0.319, 0.308, 0.179, 0.072, 0.035);
  part(body, 0x2f2630, 0, 1.144, 0.354, 0.268, 0.012, 0.014);
  part(body, 0xf6c351, 0.089, 1.12, 0.365, 0.013, 0.051, 0.011);
  part(body, 0xf7dda4, 0, 1.248, 0.327, 0.081, 0.061, 0.009);
  for (const s of [-1, 1])
    part(body, ink, 0.12 * s, 1.275, 0.307, 0.032, 0.134, 0.036);
  const limbs = [-1, 1].map((s) => {
    const leg = new T.Group(),
      knee = new T.Group(),
      arm = new T.Group();
    body.add(leg, arm);
    leg.add(knee);
    leg.position.set(s * 0.109, 0.91, 0);
    knee.position.y = -0.414;
    arm.position.set(0.28 * s, 1.34, 0);
    part(leg, ink, 0, -0.2, 0, 0.195, 0.5, 0.218, 0.09);
    part(knee, 0x243a50, 0, -0.19, 0, 0.151, 0.431, 0.18);
    part(knee, ink, 0, -0.4, -0.031, 0.173, 0.125, 0.268, 0.06);
    part(knee, shoe, 0, -0.462, -0.044, 0.18, 0.067, 0.29);
    part(arm, shirt, 0, -0.09, 0, 0.16, 0.28, 0.22, 0.07);
    part(arm, shirt, 0, -0.317, 0, 0.115, 0.24, 0.13);
    part(arm, shirt, 0, -0.445, -0.041, 0.134, 0.146, 0.145).rotation.x = 0.45;
    part(arm, skin, 0, -0.551, -0.06, 0.104, 0.14, 0.124).rotation.x = 0.45;
    part(body, ink, 0.163 * s, 1.32, 0, 0.045, 0.23, 0.33);
    return { leg, knee, arm, s };
  });
  let phase = 0,
    blend = 0;
  function animate(speed: number, dt: number, time: number) {
    if (mixer && actions.size >= 3) {
      const next = actions.get(
        speed < 0.12 ? "Idle" : speed > 2.7 ? "Run" : "Walk",
      )!;
      if (next !== action) {
        next.reset().play();
        if (action) next.crossFadeFrom(action, 0.22, false);
        action = next;
      }
      action.setEffectiveTimeScale(
        speed < 0.12 ? 1 : Math.max(0.6, speed / (speed > 2.7 ? 4 : 1.6)),
      );
      mixer.update(dt);
      return action.getClip().name;
    }
    blend += (Math.min(1, speed / 1.6) - blend) * (1 - Math.exp(-12 * dt));
    phase += dt * (5 + speed * 1.55);
    body.rotation.y = 0.06 * blend * Math.sin(phase);
    body.rotation.x = -0.023 * speed;
    body.position.y =
      0.008 * Math.sin(time * 2) + blend * (0.02 - 0.027 * Math.cos(2 * phase));
    for (const { leg, knee, arm, s } of limbs) {
      const swing = Math.sin(phase) * s * blend;
      leg.rotation.x = swing * (0.39 + speed * 0.063);
      arm.rotation.x = -swing * 0.6;
      knee.rotation.x =
        -Math.max(0, -s * Math.cos(phase)) * blend * (0.32 + 0.16 * speed);
    }
  }
  return {
    root,
    animate,
    dispose: () => {
      alive = false;
      mixer?.stopAllAction();
      root.traverse((o) => {
        if (o instanceof T.SkinnedMesh) o.skeleton.dispose();
      });
    },
  };
}
