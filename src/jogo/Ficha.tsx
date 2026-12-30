import { Fragment, useEffect, useState } from "react";
import { data, ESTADO, type Local } from "./catalogo";
import { Icone } from "./Icone";

const host = (u: string) => { try { return new URL(u).hostname.replace(/^www\./, ""); } catch { return u; } };
const mes = (d: string) => new Intl.DateTimeFormat("pt-BR", { month: "long", year: "numeric" }).format(new Date(`${d}-02T12:00:00`));
const Lista = ({ titulo, itens }: { titulo: string; itens: string[] }) => itens.length > 0 && <><h3>{titulo}</h3><ul>{itens.map((i) => <li key={i}>{i}</li>)}</ul></>;
/** Separa o que foi visto numa imagem de rua do que foi criado para o jogo. */
function Fachada({ r }: { r: NonNullable<Local["referencia"]> }) {
  const vista = r.visual === "observada" || r.visual === "parcial";
  return (
    <details className="hud-fachada">
      <summary>{vista && r.vista ? `Fachada baseada em imagem de ${mes(r.vista)}` : "Fachada ilustrativa, sem imagem confirmada"}</summary>
      {vista && <Lista titulo="Visto na imagem" itens={r.observado} />}
      <Lista titulo="Criado para o jogo" itens={r.ilustrativo} />
      <Lista titulo="Divergências" itens={r.conflitos} />
    </details>
  );
}
export function Ficha({ local, dentro, aoFechar, aoIr }: { local: Local; dentro: boolean; aoFechar(): void; aoIr(): void }) {
  const [copiado, setCopiado] = useState<"sim" | "nao" | null>(null);
  useEffect(() => setCopiado(null), [local.id]);
  return (
    <aside className="hud-ficha" aria-label={`Dados de ${local.nome}`}>
      <header>
        <div>
          <p>{local.tipo}</p>
          <h2>{local.nome}</h2>
        </div>
        <button className="hud-icone" aria-label="Fechar ficha" onClick={aoFechar}><Icone n="fechar" /></button>
      </header>
      {!dentro && <button className="hud-principal" onClick={aoIr}>Ir até a porta <Icone n="seta" /></button>}
      <dl>
        <dt>Endereço</dt>
        <dd>{local.endereco ?? "Não informado pela fonte"}</dd>
        {local.grupo !== "Transporte" && (
          <>
            <dt>Telefone</dt>
            <dd>
              {local.telefone ? (
                <span className="hud-fone">
                  <a href={`tel:${local.telefone.replace(/\D/g, "")}`}>{local.telefone}</a>
                  <button className="hud-icone" aria-label="Copiar telefone" onClick={() => navigator.clipboard.writeText(local.telefone!).then(() => setCopiado("sim"), () => setCopiado("nao"))}><Icone n="copiar" tam={14} /></button>
                  <span role="status">{copiado === "sim" ? "Copiado" : copiado === "nao" ? "Não foi possível copiar" : ""}</span>
                </span>
              ) : "Não informado pela fonte"}
            </dd>
          </>
        )}
        {(local.site || local.redes.length > 0) && (
          <>
            <dt>Na internet</dt>
            <dd className="hud-links">
              {[local.site, ...local.redes].filter((u): u is string => !!u).map((u) => <a key={u} href={u} target="_blank" rel="noreferrer noopener">{host(u)}</a>)}
            </dd>
          </>
        )}
        {local.transporte?.map((t) => (
          <Fragment key={t.item}>
            <dt>{t.item}</dt>
            <dd>{t.valor ?? <>Indisponível<small>{t.motivo}</small></>}</dd>
          </Fragment>
        ))}
        {!local.transporte && (
          <>
            <dt>Horário</dt>
            <dd>{local.horario ? <>{local.horario.texto}<small>Fonte: {local.horario.fonte}</small></> : "Não verificado"}</dd>
          </>
        )}
      </dl>
      {local.nota && <p className="hud-nota">{local.nota}</p>}
      {local.interior && <p className="hud-nota">Interior ilustrativo. A distribuição e os produtos foram criados para o jogo e não representam a loja real.</p>}
      {local.referencia && <Fachada r={local.referencia} />}
      <details>
        <summary><i className={`hud-ponto ${local.estado}`} />{ESTADO[local.estado]}</summary>
        <ul>
          {local.fontes.map((f) => <li key={f.nome}><a href={f.url} target="_blank" rel="noreferrer noopener">{f.nome}</a> <span>{data(f.data)}</span></li>)}
        </ul>
        {local.evidencia?.data && <p>Última prova de funcionamento: {data(local.evidencia.data)}, {local.evidencia.tipo}.</p>}
        <p>Estar numa base não comprova que o comércio está aberto. Entrada e fachada são aproximadas.</p>
      </details>
    </aside>
  );
}
