import { useEffect, useState } from "react";
import { inside, nearestNode, type StreetGraph } from "./neighborhood";
import type { Position2 } from "./navigation";
import { dist, local } from "./walk-world";
export function useWalkTools({
  position,
  graph,
  go,
}: {
  position: Position2;
  graph: StreetGraph;
  go: (p: Position2) => void;
}) {
  const [tracking, track] = useState(false),
    [sound, listen] = useState(false),
    [msg, note] = useState("");
  useEffect(() => {
    if (!tracking) return;
    let alive = true,
      last: Position2 | undefined;
    if (!navigator.geolocation) {
      note("GPS indisponível");
      track(false);
      return;
    }
    const id = navigator.geolocation.watchPosition(
      ({ coords }) => {
        if (!alive) return;
        const p: Position2 = [coords.longitude, coords.latitude];
        if (!inside(p) || coords.accuracy > 45) {
          note("GPS pausado · fora do bairro ou precisão acima de 45 m");
          return;
        }
        const node = nearestNode(graph, p);
        if (!node || (last && dist(local(last), local(node.position)) < 5))
          return;
        last = node.position;
        go(last);
        note("GPS ativo · precisão de " + Math.round(coords.accuracy) + " m");
      },
      () => {
        if (alive) {
          note("GPS indisponível");
          track(false);
        }
      },
      { enableHighAccuracy: true, maximumAge: 4000, timeout: 20000 },
    );
    return () => {
      alive = false;
      navigator.geolocation.clearWatch(id);
    };
  }, [tracking, graph]);
  useEffect(() => {
    if (!sound) return;
    const ctx = new AudioContext(),
      buf = ctx.createBuffer(1, ctx.sampleRate * 4, ctx.sampleRate),
      samples = buf.getChannelData(0);
    let v = 0;
    for (let i = 0; i < samples.length; i++) {
      v = 0.96 * v + 0.04 * (Math.random() * 2 - 1);
      samples[i] =
        v * (0.24 + 0.13 * Math.sin((i * 2 * Math.PI) / samples.length));
    }
    const source = ctx.createBufferSource();
    source.buffer = buf;
    source.loop = true;
    source.connect(ctx.destination);
    source.start();
    const bird = ctx.createOscillator(),
      gain = ctx.createGain();
    gain.gain.value = 0;
    bird.connect(gain).connect(ctx.destination);
    bird.start();
    const timer = setInterval(() => {
      const t = ctx.currentTime;
      bird.frequency.setValueAtTime(1700, t);
      bird.frequency.linearRampToValueAtTime(2850, t + 0.15);
      gain.gain.setValueAtTime(0.009, t);
      gain.gain.linearRampToValueAtTime(0, t + 0.15);
    }, 5400);
    return () => {
      clearInterval(timer);
      void ctx.close();
    };
  }, [sound]);
  const [url, setUrl] = useState("");
  return {
    tracking,
    controls: (
      <>
        <strong className="gps-state">{tracking ? "GPS ligado" : ""}</strong>
        <label>
          <input
            type="checkbox"
            checked={tracking}
            onChange={(e) => track(e.target.checked)}
          />{" "}
          Acompanhar GPS durante o passeio
        </label>
        <label>
          <input
            type="checkbox"
            checked={sound}
            onChange={(e) => listen(e.target.checked)}
          />{" "}
          Sons ambientes simulados
        </label>
        <button
          onClick={async () => {
            const u = new URL(location.href);
            u.search = "";
            u.hash = "p=" + position.map((x) => x.toFixed(6)).join(",");
            setUrl(u.href);
            try {
              await navigator.clipboard.writeText(u.href);
              note("Link da posição virtual copiado.");
            } catch {
              note("Copie o link abaixo.");
            }
          }}
        >
          Copiar link da posição virtual
        </button>
        {url && (
          <input
            readOnly
            aria-label="Link da posição"
            value={url}
            onFocus={(e) => e.target.select()}
          />
        )}
        <p role="status">{msg}</p>
      </>
    ),
  };
}
