import { useEffect, useState, useRef } from 'react';
import { fetchWeather, weatherDescription, weatherTime, weatherIsStale, type WeatherData } from './weather-service';
export default function Weather() {
  const [weather, setWeather] = useState<WeatherData | null>(null), [loading, setLoading] = useState(true), [error, setError] = useState(''), [reload, setReload] = useState(0), [open, setOpen] = useState(false);
  const [clock, setClock] = useState(Date.now());
  const forceRefresh = useRef(false);
  useEffect(() => {
    let active = true; const controller = new AbortController(); setLoading(true); setError('');
    const timer = window.setTimeout(() => controller.abort(), 10000);
    const force=forceRefresh.current;forceRefresh.current=false;
    fetchWeather(controller.signal, force).then(data => { if (active) { setWeather(data); setClock(Date.now()); } }).catch(() => { if (active && !controller.signal.aborted) setError('Temperatura indisponível. Verifique sua conexão ou tente mais tarde.'); }).finally(() => { clearTimeout(timer); if (active) setLoading(false); });
    const timeoutMessage = () => { setLoading(false); setError('A consulta do tempo demorou demais. Tente novamente.'); };
    controller.signal.addEventListener('abort', timeoutMessage, { once: true });
    return () => { active = false; controller.signal.removeEventListener('abort', timeoutMessage); clearTimeout(timer); controller.abort(); };
  }, [reload]);
  useEffect(() => {
    const refresh = window.setInterval(() => { setClock(Date.now()); if (!document.hidden) setReload(r => r + 1); }, 15 * 60 * 1000);
    const resume=()=>{if(!document.hidden){setClock(Date.now());setReload(r=>r+1);}};
    document.addEventListener('visibilitychange',resume);
    return () => {clearInterval(refresh);document.removeEventListener('visibilitychange',resume);};
  }, []);
  const stale = weather && (weatherIsStale(weather, clock) || Boolean(error));
  return <section className="weather-widget" aria-label="Tempo no KM 18"><button className="weather-summary" aria-expanded={open} onClick={() => setOpen(o => !o)}><span aria-hidden="true">{weather?.current.is_day ? '☀' : '☾'}</span><span><strong>{weather ? `${weather.current.temperature_2m.toLocaleString('pt-BR', { maximumFractionDigits: 1 })} °C` : loading ? 'Consultando…' : 'Tempo indisponível'}</strong><small>KM 18 · {stale ? 'dado desatualizado' : 'estimativa regional'}</small></span><span className="weather-chevron">⌄</span></button><a className="weather-attribution" href="https://open-meteo.com/" target="_blank" rel="noreferrer">Open-Meteo ↗</a>
    {open && <div className="weather-detail"><strong>Tempo na região do KM 18</strong>{loading && <p role="status">Atualizando…</p>}{error && <p role="status">{error}</p>}{weather && <><p className="weather-condition">{weatherDescription(weather.current.weather_code)}</p><div className="weather-grid"><span>Sensação<strong>{weather.current.apparent_temperature.toLocaleString('pt-BR')} °C</strong></span><span>Umidade<strong>{weather.current.relative_humidity_2m}%</strong></span><span>Mínima do dia<strong>{weather.daily.temperature_2m_min[0].toLocaleString('pt-BR')} °C</strong></span><span>Máxima do dia<strong>{weather.daily.temperature_2m_max[0].toLocaleString('pt-BR')} °C</strong></span></div><p className="hint">Referência: {weatherTime(weather.current.time)} (horário de São Paulo). {stale ? 'Dado desatualizado; não corresponde necessariamente ao momento atual.' : 'Estimativa de modelo meteorológico, não um termômetro instalado no bairro.'}</p></>}
    <div className="weather-footer"><a href="https://open-meteo.com/" target="_blank" rel="noreferrer">Fonte: Open-Meteo ↗</a><button disabled={loading} onClick={() => {forceRefresh.current=true;setReload(r => r + 1);}}>Atualizar tempo</button></div></div>}
  </section>;
}
