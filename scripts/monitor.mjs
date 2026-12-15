import { writeFileSync } from "node:fs";
async function load(url, parse) {
  try {
    const r = await fetch(url, { signal: AbortSignal.timeout(20000) });
    if (!r.ok) throw Error(String(r.status));
    return parse(await r.json());
  } catch (e) {
    console.warn(url, e.message);
    return null;
  }
}
const [stations, alerts] = await Promise.all([
  load("https://transito.osasco.br/api/chuva.php", ({ data }) => {
    if (data.is_mock !== false || !data.stations.length)
      throw Error("sem medições");
    return data.stations.map(
      ({ station_name, reading_time, rain_1h, rain_24h, is_operational }) => ({
        station_name,
        reading_time,
        rain_1h,
        rain_24h,
        is_operational,
      }),
    );
  }),
  load("https://apiprevmet3.inmet.gov.br/avisos/ativos", (json) =>
    json.hoje
      .filter(
        (a) =>
          !a.encerrado && String(a.geocodes).split(",").includes("3534401"),
      )
      .map(({ descricao, severidade, inicio, fim }) => ({
        descricao,
        severidade,
        inicio,
        fim,
      })),
  ),
]);
writeFileSync(
  process.argv[2] || "public/monitor.json",
  JSON.stringify({ timestamp: Date.now(), stations, alerts }),
);
console.log("Estações", stations?.length, "Avisos", alerts?.length);
