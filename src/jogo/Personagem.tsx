import { useState } from "react";
import { Icone } from "./Icone";
import { BAIXOS, CABECAS, CABELOS, CIMAS, CORES, CORPOS, ESTAMPAS, homem, PELES, PELOS, SAPATOS, sorteia, type Visual } from "./visual";

const ABAS = ["Corpo", "Cabelo", "Roupa", "Calçado", "Acessórios"] as const;
function Opcoes<K extends string>({ nome, itens, valor, aoMudar, menos = [] }: { nome: string; itens: Record<K, string>; valor: K; aoMudar(v: K): void; menos?: readonly string[] }) {
  return (
    <div className="hud-pecas" role="group" aria-label={nome}>
      {(Object.keys(itens) as K[]).filter((k) => !menos.includes(k)).map((k) => <button key={k} aria-pressed={valor === k} onClick={() => aoMudar(k)}>{itens[k]}</button>)}
    </div>
  );
}
function Cores({ nome, cores, valor, aoMudar }: { nome: string; cores: [string, string][]; valor: number; aoMudar(i: number): void }) {
  return (
    <div className="hud-cores" role="group" aria-label={nome}>
      <span>{nome}</span>
      {cores.map(([c, n], i) => <button key={c} style={{ background: c }} aria-label={n} title={n} aria-pressed={valor === i} onClick={() => aoMudar(i)} />)}
    </div>
  );
}
const TONS = PELES.map((c, i): [string, string] => [c, `Tom ${i + 1}`]);

export function Personagem({ visual: v, aoMudar, aoGirar, aoFechar }: { visual: Visual; aoMudar(v: Visual): void; aoGirar(graus: number): void; aoFechar(): void }) {
  const [aba, setAba] = useState<(typeof ABAS)[number]>("Roupa");
  const [antes, setAntes] = useState<Visual[]>([]);
  const muda = (p: Partial<Visual>) => { setAntes((a) => [...a.slice(-29), v]); aoMudar({ ...v, ...p }); };
  return (
    <section className="hud-painel hud-personagem" aria-label="Personagem">
      <header>
        <h2>Personagem</h2>
        <button className="hud-icone" aria-label="Fechar personagem" onClick={aoFechar}><Icone n="fechar" /></button>
      </header>
      <div className="hud-opcoes" role="group" aria-label="Partes">
        {ABAS.map((a) => <button key={a} aria-pressed={aba === a} onClick={() => setAba(a)}>{a}</button>)}
      </div>
      <div className="hud-guarda">
        {aba === "Corpo" && <><Opcoes nome="Corpo" itens={CORPOS} valor={v.corpo} aoMudar={(corpo) => muda({ corpo })} /><Cores nome="Pele" cores={TONS} valor={v.pele} aoMudar={(pele) => muda({ pele })} />{homem(v) && <label className="hud-linha"><input type="checkbox" checked={v.barba} onChange={(e) => muda({ barba: e.target.checked })} />Barba</label>}</>}
        {aba === "Cabelo" && <><Opcoes nome="Cabelo" itens={CABELOS} valor={v.cabelo} aoMudar={(cabelo) => muda({ cabelo })} /><Cores nome="Cor" cores={PELOS} valor={v.pelo} aoMudar={(pelo) => muda({ pelo })} /></>}
        {aba === "Roupa" && (
          <>
            <Opcoes nome="Parte de cima" itens={CIMAS} valor={v.cima} aoMudar={(cima) => muda({ cima })} />
            <Cores nome="Cor de cima" cores={CORES} valor={v.cimaCor} aoMudar={(cimaCor) => muda({ cimaCor })} />
            <div className="hud-pecas" role="group" aria-label="Estampa">{ESTAMPAS.map((e, i) => <button key={e} aria-pressed={v.estampa === i} onClick={() => muda({ estampa: i })}>{e}</button>)}</div>
            <Cores nome="Detalhe" cores={CORES} valor={v.cimaCor2} aoMudar={(cimaCor2) => muda({ cimaCor2 })} />
            {v.cima === "vestido" ? <p>O vestido já é a peça inteira.</p> : <><Opcoes nome="Parte de baixo" itens={BAIXOS} valor={v.baixo} aoMudar={(baixo) => muda({ baixo })} /><Cores nome="Cor de baixo" cores={CORES} valor={v.baixoCor} aoMudar={(baixoCor) => muda({ baixoCor })} /></>}
          </>
        )}
        {aba === "Calçado" && <><Opcoes nome="Calçado" itens={SAPATOS} valor={v.pes} aoMudar={(pes) => muda({ pes })} /><Cores nome="Cor" cores={CORES} valor={v.pesCor} aoMudar={(pesCor) => muda({ pesCor })} /></>}
        {aba === "Acessórios" && (
          <>
            <Opcoes nome="Na cabeça" itens={CABECAS} valor={v.cabeca} aoMudar={(cabeca) => muda({ cabeca })} />
            {v.cabeca !== "nada" && <Cores nome="Cor" cores={CORES} valor={v.cabecaCor} aoMudar={(cabecaCor) => muda({ cabecaCor })} />}
            <label className="hud-linha"><input type="checkbox" checked={v.oculos} onChange={(e) => muda({ oculos: e.target.checked })} />Óculos</label>
            <label className="hud-linha"><input type="checkbox" checked={v.mochila} onChange={(e) => muda({ mochila: e.target.checked })} />Mochila</label>
            {v.mochila && <Cores nome="Cor da mochila" cores={CORES} valor={v.mochilaCor} aoMudar={(mochilaCor) => muda({ mochilaCor })} />}
          </>
        )}
      </div>
      <footer>
        <button aria-label="Girar para a esquerda" onClick={() => aoGirar(-45)}>↺</button>
        <button aria-label="Girar para a direita" onClick={() => aoGirar(45)}>↻</button>
        <button onClick={() => muda(sorteia())}>Sortear</button>
        <button disabled={!antes.length} onClick={() => { aoMudar(antes[antes.length - 1]); setAntes(antes.slice(0, -1)); }}>Desfazer</button>
      </footer>
    </section>
  );
}
