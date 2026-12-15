import { z } from 'zod';
export const WEATHER_URL = 'https://api.open-meteo.com/v1/forecast?latitude=-23.529&longitude=-46.7988&current=temperature_2m,apparent_temperature,weather_code,is_day,relative_humidity_2m&daily=temperature_2m_max,temperature_2m_min&timezone=America%2FSao_Paulo&timeformat=unixtime&forecast_days=1';
export const weatherSchema = z.object({
  latitude: z.number(), longitude: z.number(), utc_offset_seconds: z.number(), timezone: z.literal('America/Sao_Paulo'),
  current_units: z.object({ temperature_2m: z.literal('°C'), time: z.literal('unixtime') }),
  current: z.object({ time: z.number().int().positive(), temperature_2m: z.number().min(-60).max(65), apparent_temperature: z.number().min(-80).max(85), relative_humidity_2m: z.number().min(0).max(100), weather_code: z.number().int(), is_day: z.union([z.literal(0), z.literal(1)]) }),
  daily: z.object({ time: z.array(z.number()).min(1), temperature_2m_max: z.array(z.number()).min(1), temperature_2m_min: z.array(z.number()).min(1) }),
}).refine(w => w.daily.temperature_2m_min[0] <= w.daily.temperature_2m_max[0], 'Temperaturas diárias incoerentes');
export type WeatherData = z.infer<typeof weatherSchema>;
export function weatherDescription(code: number) {
  if (code === 0) return 'Céu limpo'; if (code >= 1 && code <= 3) return 'Parcialmente nublado / nublado';
  if ([45,48].includes(code)) return 'Nevoeiro'; if (code >= 51 && code <= 67) return 'Chuva ou garoa';
  if (code >= 71 && code <= 77) return 'Precipitação invernal'; if (code >= 80 && code <= 86) return 'Pancadas';
  if (code >= 95 && code <= 99) return 'Trovoadas'; return 'Condição não classificada';
}
export function weatherTime(time: number) { return new Intl.DateTimeFormat('pt-BR', { timeZone: 'America/Sao_Paulo', day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' }).format(new Date(time * 1000)); }
export function weatherIsStale(data: WeatherData, now = Date.now()) { return now - data.current.time * 1000 > 60 * 60 * 1000 || data.current.time * 1000 - now > 15 * 60 * 1000; }
let cache: { data: WeatherData; fetchedAt: number } | null = null;
export async function fetchWeather(signal: AbortSignal, force = false): Promise<WeatherData> {
  if (!force && cache && Date.now() - cache.fetchedAt < 15 * 60 * 1000 && !weatherIsStale(cache.data)) return cache.data;
  const response = await fetch(WEATHER_URL, { signal });
  if (!response.ok) throw new Error('A fonte meteorológica está indisponível.');
  const parsed = weatherSchema.safeParse(await response.json());
  if (!parsed.success) throw new Error('A fonte meteorológica retornou dados inválidos.');
  cache = { data: parsed.data, fetchedAt: Date.now() }; return parsed.data;
}
