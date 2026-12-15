import { useEffect, useRef, useState } from "react";
import * as T from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import "./atelier.css";
const models = [
  ["CasaTerrea", "Casa térrea"],
  ["Sobrado", "Sobrado com varanda"],
  ["ComercioCafe", "Café · fachada modelo"],
  ["ComercioMercado", "Mercado · fachada modelo"],
  ["PredioResidencial", "Prédio residencial"],
  ["ArvoreOiti", "Árvore de rua"],
  ["ArvoreIpe", "Ipê ilustrativo"],
  ["Floreira", "Flores e jardineira"],
  ["BancoPro", "Banco de madeira"],
  ["AbrigoPro", "Abrigo de ônibus"],
  ["PosteLED", "Poste de iluminação"],
  ["RuaCalcada", "Rua e calçada"],
  ["visitor", "Personagem animado"],
  ["study", "Trecho do bairro"],
];
export default function Atelier() {
  const canvas = useRef<HTMLCanvasElement>(null);
  const [selected, select] = useState("CasaTerrea");
  const [status, setStatus] = useState("Carregando modelo…");
  const [wireframe, setWireframe] = useState(false);
  const [clip, setClip] = useState("Walk");
  useEffect(() => {
    let disposed = false,
      frame = 0;
    const scene = new T.Scene();
    scene.background = new T.Color("#dce4e1");
    const renderer = new T.WebGLRenderer({
      canvas: canvas.current!,
      antialias: true,
    });
    renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
    renderer.toneMapping = T.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.12;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = T.PCFSoftShadowMap;
    const camera = new T.PerspectiveCamera(42, 1, 0.03, 1000);
    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.maxPolarAngle = Math.PI * 0.49;
    scene.add(new T.HemisphereLight(0xd6ecff, 0xb49b79, 2));
    const sun = new T.DirectionalLight(0xffe5c4, 3);
    sun.position.set(15, 25, 12);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    Object.assign(sun.shadow.camera, {
      left: -30,
      right: 30,
      top: 30,
      bottom: -30,
      far: 100,
    });
    sun.shadow.normalBias = 0.025;
    scene.add(sun);
    const ground = new T.Mesh(
      new T.PlaneGeometry(1000, 1000),
      new T.MeshStandardMaterial({ color: 0xc7c9bd, roughness: 1 }),
    );
    ground.rotation.x = -Math.PI / 2;
    ground.position.y = -0.025;
    ground.receiveShadow = true;
    scene.add(ground);
    let mixer: T.AnimationMixer | undefined;
    const base = import.meta.env.BASE_URL + "models/";
    const url =
      base +
      (selected === "visitor"
        ? "visitor.glb"
        : selected === "study"
          ? "km18-study.glb"
          : "km18-pro.glb");
    setStatus("Carregando modelo…");
    function release(object: T.Object3D) {
      const geometries = new Set<T.BufferGeometry>(),
        materials = new Set<T.Material>(),
        textures = new Set<T.Texture>();
      object.traverse((o) => {
        if (o instanceof T.Mesh) {
          geometries.add(o.geometry);
          (Array.isArray(o.material) ? o.material : [o.material]).forEach(
            (m) => {
              materials.add(m);
              Object.values(m).forEach((v) => {
                if (v instanceof T.Texture) textures.add(v);
              });
            },
          );
        }
      });
      geometries.forEach((g) => g.dispose());
      materials.forEach((m) => m.dispose());
      textures.forEach((t) => t.dispose());
    }
    new GLTFLoader().load(
      url,
      (gltf) => {
        if (disposed) {
          release(gltf.scene);
          return;
        }
        let object: T.Object3D = gltf.scene;
        if (!["visitor", "study"].includes(selected)) {
          const source = gltf.scene.getObjectByName(selected);
          if (!source) {
            release(gltf.scene);
            setStatus("Modelo não encontrado no arquivo.");
            return;
          }
          // Keep unused meshes attached but hidden so the complete resource set is disposed.
          gltf.scene.traverse((o) => {
            if (o instanceof T.Mesh) o.visible = o === source;
          });
          object = source;
        }
        gltf.scene.traverse((o) => {
          if (o instanceof T.Mesh) {
            o.castShadow = o.receiveShadow = true;
            (Array.isArray(o.material) ? o.material : [o.material]).forEach(
              (m) => {
                if (m instanceof T.MeshStandardMaterial)
                  m.wireframe = wireframe;
              },
            );
          }
        });
        scene.add(gltf.scene);
        object.updateWorldMatrix(true, true);
        const box = new T.Box3().setFromObject(object),
          center = box.getCenter(new T.Vector3()),
          size = box.getSize(new T.Vector3());
        const radius = Math.max(size.x, size.y, size.z) * 0.85;
        controls.target.copy(center);
        camera.position
          .copy(center)
          .add(new T.Vector3(radius * 0.95, radius * 0.65, radius * 1.5));
        controls.minDistance = Math.max(0.4, radius * 0.15);
        controls.maxDistance = radius * 6;
        controls.update();
        if (selected === "visitor") {
          mixer = new T.AnimationMixer(gltf.scene);
          const animation = gltf.animations.find((a) => a.name === clip);
          if (animation) mixer.clipAction(animation).play();
        }
        const triangles = (() => {
          let n = 0;
          object.traverse((o) => {
            if (o instanceof T.Mesh)
              n +=
                (o.geometry.index?.count ??
                  o.geometry.attributes.position.count) / 3;
          });
          return Math.round(n);
        })();
        setStatus(
          `${size.x.toFixed(1)} × ${size.z.toFixed(1)} × ${size.y.toFixed(1)} m · ${triangles.toLocaleString("pt-BR")} triângulos`,
        );
      },
      undefined,
      () => {
        if (!disposed)
          setStatus(
            "Não foi possível carregar o modelo. Verifique os arquivos em public/models.",
          );
      },
    );
    const resize = () => {
      const c = canvas.current!;
      renderer.setSize(c.clientWidth, c.clientHeight, false);
      camera.aspect = c.clientWidth / Math.max(1, c.clientHeight);
      camera.updateProjectionMatrix();
    };
    const observer = new ResizeObserver(resize);
    observer.observe(canvas.current!);
    resize();
    const clock = new T.Clock();
    const loop = () => {
      if (disposed) return;
      frame = requestAnimationFrame(loop);
      mixer?.update(Math.min(clock.getDelta(), 0.05));
      controls.update();
      renderer.render(scene, camera);
    };
    loop();
    return () => {
      disposed = true;
      cancelAnimationFrame(frame);
      observer.disconnect();
      mixer?.stopAllAction();
      controls.dispose();
      release(scene);
      sun.shadow.dispose();
      renderer.dispose();
    };
  }, [selected, wireframe, clip]);
  return (
    <main className="atelier">
      <aside className="atelier-panel">
        <a href="./" className="atelier-back">
          ← Voltar ao bairro
        </a>
        <span className="atelier-kicker">KM18 / ATELIÊ DE MODELOS</span>
        <h1>
          Um bairro.
          <br />
          Mais detalhes.
        </h1>
        <p>
          Biblioteca 3D original para o passeio virtual. Explore volumes,
          fachadas e objetos em escala métrica.
        </p>
        <label htmlFor="asset">Modelo</label>
        <select
          id="asset"
          value={selected}
          onChange={(e) => select(e.target.value)}
        >
          {models.map(([id, name]) => (
            <option key={id} value={id}>
              {name}
            </option>
          ))}
        </select>
        <label className="atelier-toggle">
          <input
            type="checkbox"
            checked={wireframe}
            onChange={(e) => setWireframe(e.target.checked)}
          />{" "}
          Mostrar malha
        </label>
        {selected === "visitor" && (
          <>
            <label htmlFor="animation">Animação</label>
            <select
              id="animation"
              value={clip}
              onChange={(e) => setClip(e.target.value)}
            >
              {["Idle", "Walk", "Run"].map((a) => (
                <option key={a}>{a}</option>
              ))}
            </select>
          </>
        )}
        <output aria-live="polite">{status}</output>
        <div className="atelier-downloads">
          <a
            href={`${import.meta.env.BASE_URL}models/${selected === "visitor" ? "visitor.glb" : selected === "study" ? "km18-study.glb" : "km18-pro.glb"}`}
            download
          >
            Baixar GLB ↗
          </a>
        </div>
        <small>
          {selected === "study"
            ? "Traçado e pegadas do projeto. Estudo com terreno plano; alturas, fachadas e vegetação aproximadas."
            : "Modelos ilustrativos. Fachadas e espécies não representam levantamento dos imóveis do bairro."}{" "}
          Fontes geográficas e licenças preservadas no README.
        </small>
      </aside>
      <section
        className="atelier-stage"
        aria-label="Visualizador de modelos 3D"
      >
        <canvas ref={canvas} />
        <span className="atelier-hint">
          Arraste para girar · Role para aproximar · Botão direito para deslocar
        </span>
      </section>
    </main>
  );
}
