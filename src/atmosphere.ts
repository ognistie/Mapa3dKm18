import * as T from "three";
import { fetchWeather, weatherIsStale } from "./weather-service";
export function atmosphere(
  scene: T.Scene,
  sun: T.DirectionalLight,
  sky: T.Texture,
  signal: AbortSignal,
) {
  const hemi = scene.children.find(
    (o) => o instanceof T.HemisphereLight,
  ) as T.HemisphereLight;
  const fog = scene.fog as T.FogExp2;
  const night = new T.Color("#102040"),
    cloud = new T.Color("#8da5b9"),
    day = new T.Color("#d4e2e7"),
    skyColor = new T.Color();
  const drops = new Float32Array(420 * 6);
  for (let i = 0; i < drops.length; i += 6) {
    drops[i] = drops[i + 3] = Math.random() * 30 - 15;
    drops[i + 2] = drops[i + 5] = Math.random() * 30 - 15;
    drops[i + 1] = Math.random() * 16;
  }
  const geo = new T.BufferGeometry(),
    attr = new T.BufferAttribute(drops, 3);
  geo.setAttribute("position", attr);
  const rain = new T.LineSegments(
    geo,
    new T.LineBasicMaterial({
      color: 0xd2efff,
      transparent: true,
      opacity: 0.55,
    }),
  );
  rain.frustumCulled = false;
  rain.visible = false;
  scene.add(rain);
  const lamp = new T.PointLight(0xffd6a3, 0, 19, 1.6);
  scene.add(lamp);
  let mode = "dia",
    dark = false,
    wet = false,
    start = 0;
  async function set(value: string) {
    mode = value;
    dark = value === "noite";
    wet = value === "chuva";
    start = performance.now();
    if (value === "auto") {
      try {
        const w = await fetchWeather(signal);
        if (signal.aborted || mode !== "auto") return;
        if (weatherIsStale(w)) throw Error();
        dark = !w.current.is_day;
        const c = w.current.weather_code;
        wet = (c >= 51 && c <= 67) || (c >= 80 && c <= 82) || c >= 95;
        return (
          "Estimativa regional · " +
          (dark ? "noite" : "dia") +
          (wet ? " com chuva" : "")
        );
      } catch {
        return "Tempo regional indisponível. Cena diurna.";
      }
    }
  }
  function tick(now: number, dt: number, pos: T.Vector3) {
    const f =
      mode === "ciclo"
        ? (1 - Math.cos(((now - start) * Math.PI) / 60000)) / 2
        : Number(dark);
    hemi.intensity = 1.86 - f * 1.22;
    sun.intensity = (wet ? 1 : 2.32) * (1 - 0.94 * f);
    lamp.position.copy(pos);
    lamp.position.y += 3;
    lamp.intensity = 42 * f;
    skyColor.copy(wet ? cloud : day).lerp(night, f);
    scene.background = f === 0 && !wet ? sky : skyColor;
    fog.color.copy(skyColor);
    fog.density = wet ? 0.029 : 0.0105;
    rain.visible = wet;
    if (!wet) return;
    rain.position.copy(pos);
    for (let i = 1; i < drops.length; i += 6) {
      drops[i] = (drops[i] - dt * 12 + 16) % 16;
      drops[i + 3] = drops[i] + 0.31;
    }
    attr.needsUpdate = true;
  }
  return { set, tick };
}
