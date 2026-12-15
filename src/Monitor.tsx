import { useState, useEffect } from "react";
type Snapshot = {
  timestamp: number;
  stations:
    | {
        station_name: string;
        reading_time: string;
        rain_1h: number;
        rain_24h: number;
        is_operational: boolean;
      }[]
    | null;
  alerts:
    | { descricao: string; severidade: string; inicio: string; fim: string }[]
    | null;
};
export function Monitor() {
  const [data, set] = useState<Snapshot>();
  const [now, tick] = useState(Date.now);
  useEffect(() => {
    const c = new AbortController();
    const refresh = () => {
      tick(Date.now());
      fetch(import.meta.env.BASE_URL + "monitor.json", {
        signal: c.signal,
        cache: "no-store",
      })
        .then((r) => {
          if (!r.ok) throw Error();
          return r.json();
        })
        .then(set)
        .catch(() => set(undefined));
    };
    refresh();
    const id = setInterval(refresh, 300000);
    return () => {
      c.abort();
      clearInterval(id);
    };
  }, []);
  const stale = !data || now - data.timestamp > 3600000;
  return (
    <details className="km-layers">
      <summary>Chuva e avisos de Osasco</summary>
      {data && (
        <p>
          Consulta de{" "}
          {new Date(data.timestamp).toLocaleString("pt-BR", {
            timeZone: "America/Sao_Paulo",
          })}{" "}
          · Brasília
        </p>
      )}
      {stale && (
        <p>Consulta indisponível ou desatualizada. Confira as fontes.</p>
      )}
      <a href="https://alertas2.inmet.gov.br/" target="_blank" rel="noreferrer">
        Avisos oficiais do INMET ↗
      </a>
      {!stale &&
        (!data.alerts ? (
          <p>Consulta indisponível.</p>
        ) : data.alerts.length ? (
          data.alerts.map((a, i) => (
            <p key={i}>
              {a.descricao} · {a.severidade} · {a.inicio} a {a.fim}
            </p>
          ))
        ) : (
          <p>Sem aviso municipal retornado na consulta.</p>
        ))}
      <p>
        Monitor regional · horários conforme a fonte. Não representa medição no
        KM 18 nem alerta em tempo real.
      </p>
      {data?.stations?.map((s) => (
        <p key={s.station_name}>
          <strong>{s.station_name}</strong>
          <br />
          {s.reading_time} ·{" "}
          {s.is_operational &&
          Number.isFinite(s.rain_1h) &&
          Number.isFinite(s.rain_24h)
            ? s.rain_1h + " mm em 1 h · " + s.rain_24h + " mm em 24 h"
            : "indisponível"}
        </p>
      ))}
      <a
        href="https://transito.osasco.br/chuva.php"
        target="_blank"
        rel="noreferrer"
      >
        Trânsito Osasco · dados atribuídos ao CEMADEN ↗
      </a>
    </details>
  );
}
