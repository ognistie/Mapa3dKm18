import { useEffect, useId, useMemo, useRef, useState } from "react";
import { busca, type Achado, type Catalogo } from "./catalogo";
import { Icone } from "./Icone";

const GRUPOS = ["Alimentação", "Compras", "Saúde", "Beleza", "Serviços", "Veículos", "Transporte", "Ruas"];
export function Busca({ catalogo, perto, aoEscolher }: { catalogo: Catalogo; perto: [number, number]; aoEscolher(a: Achado): void }) {
  const [aberta, setAberta] = useState(false);
  const [termo, setTermo] = useState("");
  const [grupo, setGrupo] = useState<string | null>(null);
  const [ativo, setAtivo] = useState(0);
  const campo = useRef<HTMLInputElement>(null), caixa = useRef<HTMLDivElement>(null), lista = useRef<HTMLUListElement>(null);
  const id = useId();
  // A lista não pode se reordenar enquanto a pessoa lê: a distância usa a posição de quando a busca abriu.
  const [de, setDe] = useState(perto);
  const achados = useMemo(() => (aberta ? busca(catalogo, termo, grupo, de) : []), [aberta, catalogo, termo, grupo, de]);

  useEffect(() => {
    const tecla = (e: KeyboardEvent) => {
      const digitando = (e.target as HTMLElement).matches?.("input, textarea, select");
      if ((e.key === "/" && !digitando) || (e.key.toLowerCase() === "k" && (e.ctrlKey || e.metaKey))) { e.preventDefault(); campo.current?.focus(); }
    };
    const fora = (e: PointerEvent) => { if (!caixa.current?.contains(e.target as Node)) setAberta(false); };
    window.addEventListener("keydown", tecla, true);
    window.addEventListener("pointerdown", fora, true);
    return () => { window.removeEventListener("keydown", tecla, true); window.removeEventListener("pointerdown", fora, true); };
  }, []);
  useEffect(() => { lista.current?.children[ativo]?.scrollIntoView({ block: "nearest" }); }, [ativo]);

  const escolhe = (a: Achado) => { aoEscolher(a); setAberta(false); setTermo(""); campo.current?.blur(); };
  return (
    <div className="hud-busca" ref={caixa}>
      <div className="hud-campo">
        <Icone n="busca" />
        <input
          ref={campo} value={termo} placeholder="Buscar rua, comércio ou transporte" spellCheck={false}
          role="combobox" aria-label="Buscar no bairro" aria-expanded={aberta} aria-controls={id} aria-autocomplete="list"
          aria-activedescendant={aberta && achados[ativo] ? `${id}-${ativo}` : undefined}
          onFocus={() => { setDe(perto); setAberta(true); setAtivo(0); }}
          onChange={(e) => { setTermo(e.target.value); setAtivo(0); setAberta(true); }}
          onKeyDown={(e) => {
            if (e.key === "ArrowDown") { e.preventDefault(); setAtivo((i) => Math.min(achados.length - 1, i + 1)); }
            else if (e.key === "ArrowUp") { e.preventDefault(); setAtivo((i) => Math.max(0, i - 1)); }
            else if (e.key === "Enter" && achados[ativo]) escolhe(achados[ativo]);
            else if (e.key === "Escape") { setAberta(false); setTermo(""); campo.current?.blur(); }
          }}
        />
        {!termo && <kbd>/</kbd>}
        {termo && <button className="hud-icone" aria-label="Limpar busca" onClick={() => { setTermo(""); campo.current?.focus(); }}><Icone n="fechar" tam={13} /></button>}
      </div>
      {aberta && (
        <div className="hud-achados">
          <div className="hud-grupos" role="group" aria-label="Filtrar por tipo">
            {GRUPOS.map((g) => (
              <button key={g} aria-pressed={grupo === g} onClick={() => { setGrupo(grupo === g ? null : g); setAtivo(0); campo.current?.focus(); }}>{g}</button>
            ))}
          </div>
          <ul id={id} role="listbox" aria-label="Resultados" ref={lista}>
            {achados.map((a, i) => (
              <li key={a.t === "rua" ? a.rua.nome : a.local.id} id={`${id}-${i}`} role="option" aria-selected={i === ativo} onPointerMove={() => setAtivo(i)} onClick={() => escolhe(a)}>
                <span>{a.t === "rua" ? a.rua.nome : a.local.nome}</span>
                <small>{a.t === "rua" ? "Rua" : a.local.interior ? `${a.local.tipo} · dá para entrar` : a.local.tipo}</small>
              </li>
            ))}
          </ul>
          {achados.length === 0 && <p className="hud-nada">Nada encontrado no recorte. Tente outro nome ou retire o filtro.</p>}
          <p className="hud-rodape">{catalogo.locais.length} locais consultados em {catalogo.consulta.split("-").reverse().join("/")}</p>
        </div>
      )}
    </div>
  );
}
