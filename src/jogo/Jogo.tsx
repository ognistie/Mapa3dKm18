import { useCallback, useEffect, useMemo, useRef, useState, type RefObject } from "react";
import { fetchWeather, weatherDescription, weatherIsStale, weatherTime, type WeatherData } from "../weather-service";
import { Busca } from "./Busca";
import { ruaMaisProxima, type Achado, type Catalogo } from "./catalogo";
import { Ficha } from "./Ficha";
import { Icone } from "./Icone";
import { MapaLocal } from "./MapaLocal";
import { carrega, guarda, type Preferencias } from "./preferencias";
import { Personagem } from "./Personagem";
import { carregaVisual, descreve, guardaVisual, type Visual } from "./visual";
import { solta } from "./teclas";
import type { Comando, Estado } from "./ponte";
import type { Conexao, Medida } from "./useJogo";
import { Chuva } from "./Chuva";
import "./jogo.css";

const NIVEIS = ["Leve", "Médio", "Alto"] as const;
const TECLAS: [string, string][] = [["W A S D", "andar ou mover a câmera"], ["Shift", "correr ou pedalar mais rápido"], ["Espaço", "pular; na bicicleta, frear"], ["Arrastar", "olhar em volta"], ["Roda do mouse", "aproximar"], ["E", "interagir, subir ou descer da bicicleta"], ["V", "trocar entre rua e vista aérea"], ["R", "voltar à calçada, se ficar preso"], ["/", "buscar"], ["Esc", "fechar painéis"]];
const relogio = (h: number) => { const m = Math.round(h * 60) % 1440; return `${String(Math.floor(m / 60)).padStart(2, "0")}:${String(m % 60).padStart(2, "0")}`; };

export interface Ligacao { conexao: Conexao; estado: Estado | null; medida: Medida | null; manda(c: Comando): void; reconecta(): void; parte?: number; erro?: string }
export interface Avisos { sel(id: string | null): void; aviso(titulo: string, corpo: string): void }
/** Toda a interface é esta camada. O bairro vem de um de dois motores: o Unreal, como vídeo (JogoUnreal.tsx), ou o navegador mesmo (JogoLeve.tsx). */
export function Jogo({ usa, leve = false, outra }: { usa(tela: RefObject<HTMLDivElement | null>, avisos: Avisos): Ligacao; leve?: boolean; outra?: { nome: string; href: string } }) {
  const tela = useRef<HTMLDivElement>(null);
  const [catalogo, setCatalogo] = useState<Catalogo | null>(null);
  const [erroCatalogo, setErroCatalogo] = useState(false);
  const [sel, setSel] = useState<string | null>(null);
  const [aviso, setAviso] = useState<{ titulo: string; corpo: string } | null>(null);
  const [painel, setPainel] = useState<"ajustes" | "ajuda" | "personagem" | "chuva" | null>(null);
  const [hora, setHora] = useState<number | null>(null);
  const [visual, setVisual] = useState<Visual>(carregaVisual);
  const [pref, setPref] = useState<Preferencias>(carrega);
  const { conexao, estado, medida, manda, reconecta, parte, erro } = usa(tela, { sel: setSel, aviso: (titulo, corpo) => setAviso({ titulo, corpo }) });
  const pronto = conexao === "pronto" && estado !== null;

  const carregaCatalogo = useCallback(() => {
    setErroCatalogo(false);
    fetch(`${import.meta.env.BASE_URL}data/catalogo.json`).then((r) => (r.ok ? r.json() : Promise.reject(r.status))).then(setCatalogo, () => setErroCatalogo(true));
  }, []);
  useEffect(carregaCatalogo, [carregaCatalogo]);

  const mudaPref = useCallback((p: Partial<Preferencias>) => setPref((a) => { const n = { ...a, ...p }; guarda(n); return n; }), []);
  // O canal de dados às vezes descarta o que é enviado no primeiro instante; por isso tudo vai de novo pouco depois.
  const [reenvio, setReenvio] = useState(0);
  useEffect(() => { if (!pronto) return; const L = [800, 3000].map((ms, i) => setTimeout(() => setReenvio(i + 1), ms)); return () => { L.forEach(clearTimeout); setReenvio(0); }; }, [pronto]);
  useEffect(() => { if (pronto) { manda({ t: "sens", valor: pref.sensibilidade }); manda({ t: "calma", ligada: pref.calma }); if (leve) manda({ t: "som", ligado: pref.som }); } }, [pronto, manda, leve, pref.sensibilidade, pref.calma, pref.som, reenvio]);
  useEffect(() => { if (pronto) manda({ t: "roupa", texto: descreve(visual) }); }, [pronto, manda, visual, reenvio]);
  // O jogo continua aberto quando a página recarrega: o estado do espelho vai sempre, ligado ou não.
  const noEspelho = painel === "personagem";
  useEffect(() => { if (pronto) manda({ t: "espelho", ligado: noEspelho }); }, [pronto, noEspelho, manda, reenvio]);
  // Painel aberto não move o personagem: solta o que estava apertado.
  useEffect(() => { if (painel) { solta(); manda({ t: "solta" }); } }, [painel, manda]);
  const andou = (estado?.velocidade ?? 0) > 3;
  useEffect(() => { if (andou && !pref.ajudaVista) { const t = setTimeout(() => mudaPref({ ajudaVista: true }), 4000); return () => clearTimeout(t); } }, [andou, pref.ajudaVista, mudaPref]);

  const foca = useCallback(() => tela.current?.focus({ preventScroll: true }), []);
  const fechaTudo = useCallback(() => { setPainel(null); setAviso(null); setSel(null); manda({ t: "sel", id: null }); foca(); }, [manda, foca]);
  const escolhe = useCallback((a: Achado) => {
    setAviso(null);
    if (a.t === "rua") { setSel(null); manda({ t: "sel", id: null }); manda({ t: "ver", x: a.rua.at[0], y: a.rua.at[1] }); }
    else { setSel(a.local.id); manda({ t: "modo", aereo: true }); manda({ t: "sel", id: a.local.id }); }
    foca();
  }, [manda, foca]);

  // A biblioteca de streaming escuta o teclado no document. Aqui, antes dela, ficam só as teclas que são da interface;
  // soltar tecla sempre passa, para o personagem não continuar andando sozinho.
  useEffect(() => {
    const filtra = (e: KeyboardEvent) => {
      const alvo = e.target as HTMLElement;
      if (e.key === "Escape") { fechaTudo(); e.stopPropagation(); return; }
      if (!alvo.closest?.(".hud")) return;
      if (alvo.matches("input, select, textarea") || ["Enter", " ", "Tab", "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"].includes(e.key)) e.stopPropagation();
    };
    document.body.addEventListener("keydown", filtra);
    return () => document.body.removeEventListener("keydown", filtra);
  }, [fechaTudo]);
  useEffect(() => { if (pronto) foca(); }, [pronto, foca]);
  const comObjeto = estado?.acao === "Devolver";                       // o aviso do objeto some quando ele volta para o lugar
  useEffect(() => { if (comObjeto) return () => setAviso(null); }, [comObjeto]);
  useEffect(() => { if (!aviso) return; const t = setTimeout(() => setAviso(null), 9000); return () => clearTimeout(t); }, [aviso]);

  const local = useMemo(() => catalogo?.locais.find((l) => l.id === sel) ?? null, [catalogo, sel]);
  const loja = catalogo?.locais.find((l) => l.id === estado?.loja) ?? null;
  const perto = catalogo?.locais.find((l) => l.id === estado?.perto) ?? null;
  const rua = useMemo(() => (catalogo && estado ? ruaMaisProxima(catalogo.ruas, estado.x, estado.y) : null), [catalogo, estado?.x, estado?.y]);
  const onde = loja ? loja.nome : rua && rua.metros < 45 ? rua.nome : "Dentro da quadra";
  const acao = !estado || estado.aereo || ((estado.movimento === "pedalando" || estado.movimento === "dirigindo") && estado.velocidade > 6) ? "" : estado.acao || (perto && perto.id !== sel ? `Ver ${perto.nome}` : "");
  const h = hora ?? estado?.hora ?? 12;
  const mudaHora = (v: number) => { setHora(v); manda({ t: "hora", h: v }); };
  useEffect(() => { if (hora !== null && estado && Math.abs(estado.hora - hora) < 0.02) setHora(null); }, [estado, hora]);

  return (
    <div className="jogo" data-leve={leve || undefined} onClickCapture={(e) => { if (e.detail > 0 && (e.target as HTMLElement).closest(".hud button:not([data-foco])")) requestAnimationFrame(() => { if (!document.activeElement?.matches("input")) foca(); }); }}>
      <div className="jogo-tela" ref={tela} tabIndex={0} role="application" aria-label="KM 18 em 3D. Use W, A, S e D para andar e arraste para olhar." />
      {!pronto && <Espera conexao={conexao} aoReconectar={reconecta} leve={leve} parte={parte} erro={erro} />}
      <div className="hud" data-pronto={pronto}>
        <div className="hud-topo">
          <h1 className="hud-marca">KM 18<span>Osasco</span></h1>
          {catalogo && pronto && <Busca catalogo={catalogo} perto={[estado.x, estado.y]} aoEscolher={escolhe} />}
          {erroCatalogo && <button className="hud-erro" onClick={carregaCatalogo}>A lista de locais não carregou. Tentar de novo</button>}
          <Tempo />
        </div>
        {local && <Ficha local={local} dentro={estado?.loja === local.id} aoFechar={() => { setSel(null); manda({ t: "sel", id: null }); foca(); }} aoIr={() => { manda({ t: "ir", id: local.id }); foca(); }} />}
        {pronto && (
          <>
            {aviso && (
              <div className="hud-aviso" role="status">
                <strong>{aviso.titulo}</strong>
                <p>{aviso.corpo}</p>
                <button className="hud-icone" aria-label="Fechar aviso" onClick={() => setAviso(null)}><Icone n="fechar" tam={13} /></button>
              </div>
            )}
            {acao && <button className="hud-acao" onClick={() => manda({ t: "inter" })}><kbd>E</kbd>{acao}</button>}
            {!pref.ajudaVista && !painel && !estado.aereo && (
              <div className="hud-inicio" role="note">
                <span><kbd>W A S D</kbd>andar</span><span><kbd>arrastar</kbd>olhar</span><span><kbd>E</kbd>interagir</span><span><kbd>V</kbd>vista aérea</span>
                <button className="hud-icone" aria-label="Fechar dica" onClick={() => mudaPref({ ajudaVista: true })}><Icone n="fechar" tam={13} /></button>
              </div>
            )}
            {!estado.aereo && (estado.movimento === "pedalando" || estado.movimento === "dirigindo") && (
              <p className="hud-bici" aria-label={`${estado.movimento === "dirigindo" ? "Carro" : "Bicicleta"} a ${Math.round(estado.velocidade)} quilômetros por hora`}>
                <strong>{Math.round(estado.velocidade)}</strong> km/h<span><kbd>Espaço</kbd> freia</span><span><kbd>Shift</kbd> acelera</span>
              </p>
            )}
            {painel === "personagem" && <Personagem visual={visual} aoMudar={(v) => { setVisual(v); guardaVisual(v); }} aoGirar={(graus) => manda({ t: "gira", graus })} aoFechar={() => { setPainel(null); foca(); }} />}
            {painel === "chuva" && <Chuva estado={estado} manda={manda} aoVer={() => { if (estado.chuva) manda({ t: "ver", x: estado.chuva.em[0], y: estado.chuva.em[1] }); foca(); }} />}
            {painel === "ajuda" && (
              <section className="hud-painel" aria-label="Controles">
                <h2>Controles</h2>
                <dl className="hud-teclas">{TECLAS.map(([k, d]) => <div key={k}><dt><kbd>{k}</kbd></dt><dd>{d}</dd></div>)}</dl>
                <p>No celular, arraste à esquerda para andar e à direita para olhar.</p>
              </section>
            )}
            {painel === "ajustes" && (
              <section className="hud-painel" aria-label="Ajustes">
                <h2>Qualidade da imagem</h2>
                <div className="hud-opcoes" role="group" aria-label="Qualidade da imagem">
                  {NIVEIS.map((n, i) => <button key={n} aria-pressed={estado.nivel === i} onClick={() => manda({ t: "q", nivel: i as 0 | 1 | 2 })}>{n}</button>)}
                </div>
                <p>{!medida ? "Medindo…" : leve ? `${medida.fps} quadros por segundo, ${medida.largura} × ${medida.altura}, ${((medida.triangulos ?? 0) / 1e6).toFixed(1).replace(".", ",")} mi de triângulos. A nitidez se ajusta sozinha para manter o jogo fluido.` : `Vídeo: ${medida.fps} quadros por segundo, ${medida.largura} × ${medida.altura}, ${medida.mbps.toFixed(0)} Mb/s`}</p>
                <h2 className="hud-sub">Câmera</h2>
                <label className="hud-linha">Sensibilidade<input type="range" min="0.3" max="2.5" step="0.1" value={pref.sensibilidade} onChange={(e) => mudaPref({ sensibilidade: Number(e.target.value) })} /><output>{pref.sensibilidade.toFixed(1).replace(".", ",")}</output></label>
                <label className="hud-linha"><input type="checkbox" checked={pref.calma} onChange={(e) => mudaPref({ calma: e.target.checked })} />Reduzir movimento da câmera</label>
                {leve && <label className="hud-linha"><input type="checkbox" checked={pref.som} onChange={(e) => mudaPref({ som: e.target.checked })} />Som da rua, dos passos e da chuva</label>}
                <button className="hud-texto" onClick={() => { manda({ t: "volta" }); setPainel(null); }}>Voltar à última calçada segura</button>
                {outra && <a href={outra.href}>{outra.nome}</a>}
                <a href="?mapa">Abrir o mapa de alagamentos</a>
              </section>
            )}
            <div className="hud-base">
              {catalogo && <MapaLocal catalogo={catalogo} estado={estado} alvo={local} aoVer={(x, y) => manda({ t: "ver", x, y })} />}
              <div className="hud-barra">
                <p className="hud-onde" aria-live="polite">{estado.aereo ? "Vista aérea" : onde}</p>
                <div className="hud-opcoes" role="group" aria-label="Câmera">
                  <button aria-pressed={!estado.aereo} onClick={() => manda({ t: "modo", aereo: false })}><Icone n="rua" />Rua</button>
                  <button aria-pressed={estado.aereo} onClick={() => manda({ t: "modo", aereo: true })}><Icone n="aerea" />Aérea</button>
                </div>
                <label className="hud-hora">
                  <Icone n={h > 5.8 && h < 18.2 ? "sol" : "lua"} />
                  <input type="range" min="0" max="23.99" step="0.05" value={h} aria-label="Hora do dia no jogo" aria-valuetext={relogio(h)} onChange={(e) => mudaHora(Number(e.target.value))} onPointerUp={foca} />
                  <output>{relogio(h)}</output>
                </label>
                {leve && <button className="hud-icone" data-foco aria-label="Chuva" aria-expanded={painel === "chuva"} onClick={() => setPainel(painel === "chuva" ? null : "chuva")}><Icone n="chuva" /></button>}
                <button className="hud-icone" data-foco aria-label="Personagem" aria-expanded={painel === "personagem"} onClick={() => { if (estado.aereo) manda({ t: "modo", aereo: false }); setPainel(painel === "personagem" ? null : "personagem"); }}><Icone n="pessoa" /></button>
                <button className="hud-icone" data-foco aria-label="Ajustes" aria-expanded={painel === "ajustes"} onClick={() => setPainel(painel === "ajustes" ? null : "ajustes")}><Icone n="ajustes" /></button>
                <button className="hud-icone" data-foco aria-label="Controles" aria-expanded={painel === "ajuda"} onClick={() => setPainel(painel === "ajuda" ? null : "ajuda")}><Icone n="ajuda" /></button>
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  );
}

function Espera({ conexao, aoReconectar, leve, parte, erro }: { conexao: string; aoReconectar(): void; leve: boolean; parte?: number; erro?: string }) {
  const [seg, setSeg] = useState(0);
  useEffect(() => { setSeg(0); const t = setInterval(() => setSeg((s) => s + 1), 1000); return () => clearInterval(t); }, [conexao]);
  return (
    <div className="jogo-espera" role="status">
      {conexao === "caiu" ? (
        <>
          <p>{leve ? "O bairro não abriu." : "A conexão com o jogo caiu."}</p>
          <small>{leve ? erro : "Se a janela do terminal foi fechada, abra o jogo de novo por ela."}</small>
          <button onClick={aoReconectar}>{leve ? "Tentar de novo" : "Conectar de novo"}</button>
        </>
      ) : (
        <>
          <i className="jogo-fio" style={leve ? { transform: `scaleX(${Math.max(0.04, parte ?? 0)})`, animation: "none" } : undefined} />
          <p>{conexao === "conectando" ? "Abrindo o bairro" : "Preparando as ruas"}</p>
          {(!leve || seg > 6) && <small>{leve ? "Baixando as quadras em volta. O resto chega enquanto você anda." : seg < 90 ? "Leva cerca de um minuto na primeira vez." : "Está demorando mais que o normal. Confira se a janela do terminal mostra algum erro."}</small>}
        </>
      )}
    </div>
  );
}

function Tempo() {
  const [d, setD] = useState<WeatherData | "erro" | null>(null);
  useEffect(() => {
    const c = new AbortController();
    const pede = () => fetchWeather(c.signal).then(setD, () => { if (!c.signal.aborted) setD((a) => (a && a !== "erro" ? a : "erro")); });
    pede();
    const t = setInterval(pede, 15 * 60 * 1000);
    return () => { c.abort(); clearInterval(t); };
  }, []);
  if (!d) return null;
  if (d === "erro") return <p className="hud-tempo">Tempo indisponível</p>;
  return (
    <p className="hud-tempo" title={`Open-Meteo, dado de ${weatherTime(d.current.time)}`}>
      <strong>{Math.round(d.current.temperature_2m)}°</strong>
      <span>{weatherDescription(d.current.weather_code).split(" / ")[0]} em Osasco{weatherIsStale(d) ? ", dado antigo" : ""}</span>
    </p>
  );
}
