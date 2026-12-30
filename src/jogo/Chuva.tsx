import type { Comando, Estado } from "./ponte";

const CHUVAS = [["Nenhuma", 0], ["Fraca", 8], ["Forte", 40], ["Temporal", 95]] as const;
const metros = (m: number) => (m < 0.995 ? `${Math.round(m * 100)} cm` : `${m.toFixed(1).replace(".", ",")} m`);

/** Chuva da versão leve: a água escorre pelo relevo do bairro. Simulação ilustrativa, nunca previsão. */
export function Chuva({ estado, manda, aoVer }: { estado: Estado; manda(c: Comando): void; aoVer(): void }) {
  const c = estado.chuva, mm = c?.mm ?? 0, bueiros = c?.bueiros ?? true;
  return (
    <section className="hud-painel" aria-label="Chuva">
      <h2>Chuva no relevo do KM 18</h2>
      <div className="hud-opcoes" role="group" aria-label="Força da chuva">
        {CHUVAS.map(([n, v]) => <button key={n} aria-pressed={mm === v} onClick={() => manda({ t: "chuva", mm: v, bueiros })}>{n}</button>)}
      </div>
      <label className="hud-linha">Intensidade<input type="range" min="0" max="150" step="1" value={mm} onChange={(e) => manda({ t: "chuva", mm: Number(e.target.value), bueiros })} /><output>{mm} mm/h</output></label>
      <label className="hud-linha"><input type="checkbox" checked={!bueiros} onChange={(e) => manda({ t: "chuva", mm, bueiros: !e.target.checked })} />Bocas de lobo entupidas</label>
      {c && (
        <>
          <p aria-live="polite">Já choveram {c.acumulado.toFixed(1).replace(".", ",")} mm. {c.fundo > 0.05 ? `A água mais funda perto de você tem ${metros(c.fundo)}.` : "Ainda não juntou água perto de você."}</p>
          {c.fundo > 0.05 && <button className="hud-texto" onClick={aoVer}>Ver de cima onde junta mais água</button>}
          <button className="hud-texto" onClick={() => manda({ t: "chuva", mm: -1, bueiros })}>Secar o bairro</button>
        </>
      )}
      <p>Simulação ilustrativa sobre o relevo do modelo. Não considera galerias, córregos nem infiltração e não serve como alerta. Em emergência, ligue 199 (Defesa Civil).</p>
    </section>
  );
}
