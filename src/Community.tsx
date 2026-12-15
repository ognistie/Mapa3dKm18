import { useState } from "react";
import type { Position2 } from "./navigation";
type Account = {
  admin: boolean;
  name: string;
  reports: {
    mine: number;
    approved: number;
    photo: number;
    x: number;
    y: number;
    date: string;
    id: number;
  }[];
};
async function api(action: string, data: object = {}) {
  const r = await fetch("/api/" + action, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-KM18": "1" },
    body: JSON.stringify(data),
  });
  if (!r.ok)
    throw Error(
      r.status === 401
        ? "Entre novamente."
        : r.status === 429
          ? "Limite excedido. Aguarde."
          : "Confira os dados e a conexão com a API.",
    );
  return r.json();
}
export function Community({ position }: { position: Position2 }) {
  const [account, set] = useState<Account>(),
    [msg, status] = useState(""),
    [preview, view] = useState(""),
    [busy, pending] = useState(false);
  if (!import.meta.env.DEV && import.meta.env.VITE_COMMUNITY !== "1")
    return null;
  async function run(action: string, data: object = {}) {
    pending(true);
    status("");
    view("");
    try {
      const r = await api(action, data);
      if (action === "logout") set(undefined);
      else if (action === "photo") view("data:image/jpeg;base64," + r.photo);
      else set(r.reports ? r : await api("list"));
    } catch (e) {
      status(String(e));
    } finally {
      pending(false);
    }
  }
  return (
    <details>
      <summary>Comunidade · servidor próprio</summary>
      {!account ? (
        <form
          onSubmit={(e) => {
            e.preventDefault();
            const form = e.currentTarget;
            const fields = new FormData(form);
            void run(
              (e.nativeEvent as SubmitEvent).submitter?.id === "register"
                ? "register"
                : "login",
              Object.fromEntries(fields),
            );
            form.reset();
          }}
        >
          <input
            required
            name="name"
            placeholder="Usuário · 3 a 32 caracteres"
            pattern="[a-zA-Z0-9_]{3,32}"
          />
          <input
            name="password"
            required
            type="password"
            minLength={12}
            maxLength={128}
            placeholder="Senha · mínimo 12 caracteres"
          />
          <button disabled={busy}>Entrar</button>
          <button disabled={busy} id="register">
            Criar conta
          </button>
          <button type="button" onClick={() => run("list")}>
            Retomar sessão
          </button>
        </form>
      ) : (
        <>
          <h3>
            {account.admin ? "Moderação" : "Relatos"} · {account.name}
          </h3>
          <p>
            Envie apenas observações reais neste ponto virtual. Evite pessoas,
            placas e dados privados. Moderadores veem a foto. Após aprovação,
            outros usuários veem data e posição aproximada. Aprovação não
            certifica o evento.
          </p>
          <form
            onSubmit={async (e) => {
              e.preventDefault();
              const form = e.currentTarget;
              const file = new FormData(form).get("image") as File;
              if (file.size > 2000000) {
                status("Limite de 2 MB");
                return;
              }
              const photo = file.size
                ? await new Promise<string>((resolve, reject) => {
                    const reader = new FileReader();
                    reader.onload = () =>
                      resolve(String(reader.result).split(",")[1]);
                    reader.onerror = reject;
                    reader.readAsDataURL(file);
                  })
                : null;
              await run("report", {
                p: position,
                nonce: crypto.randomUUID(),
                photo,
              });
              form.reset();
            }}
          >
            <input
              name="image"
              type="file"
              accept="image/jpeg,image/png,image/webp"
            />
            <button disabled={busy}>Enviar relato para moderação</button>
          </form>
          {account.reports.map((r) => (
            <article key={r.id}>
              <p>
                {r.date.slice(0, 10)} · {r.y}, {r.x} ·{" "}
                {r.approved ? "Publicado" : "Pendente"}
              </p>
              {!!r.photo && (account.admin || !!r.mine) && (
                <button onClick={() => run("photo", { id: r.id })}>
                  Ver foto
                </button>
              )}
              {account.admin && !r.approved && (
                <button onClick={() => run("approve", { id: r.id })}>
                  Aprovar
                </button>
              )}
              {(account.admin || !!r.mine) && (
                <button
                  onClick={() => {
                    if (confirm("Excluir o relato e sua foto?"))
                      void run("delete", { id: r.id });
                  }}
                >
                  Excluir relato
                </button>
              )}
            </article>
          ))}
          {preview && <img width="240" src={preview} alt="Foto enviada" />}
          <button onClick={() => run("list")}>Atualizar</button>
          <button onClick={() => run("logout")}>Sair da conta</button>
        </>
      )}
      <p role="status">{msg}</p>
    </details>
  );
}
