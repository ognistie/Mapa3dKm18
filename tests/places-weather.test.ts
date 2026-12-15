import business from '../src/business.json';
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { placesSchema, googleMapsLink } from '../src/places';
import { streetFurniture } from '../src/street-furniture';
import {
  weatherSchema,
  weatherDescription,
  weatherIsStale,
  weatherTime,
} from '../src/weather-service';
const raw = JSON.parse(readFileSync('public/data/places.geojson', 'utf8'));
describe('locais com procedência e posição', () => {
  it('valida os pontos OSM e mantém as coordenadas dos nós da fonte', () => {
    const data = placesSchema.parse(raw);
    expect(data.features).toHaveLength(67);
    const osm = JSON.parse(
      readFileSync('tests/fixtures/osm-source-nodes.json', 'utf8'),
    );
    const positions = new Map(osm.nodes.map((e: any) => [e.id, e.coordinates]));
    for (const place of data.features.filter((p) =>
      p.id.startsWith('osm-node-'),
    ))
      expect(place.geometry.coordinates).toEqual(
        positions.get(Number(place.id.split('-').at(-1))),
      );
  });
  it('valida os dois catálogos juntos com procedência distinta', () => {
    const all = placesSchema.parse({
      type: 'FeatureCollection',
      features: [...raw.features, ...business.features],
    });
    expect(all.features).toHaveLength(180);
    for (const f of business.features) {
      expect(f.properties.streetDistance).toBeLessThanOrEqual(45);
      expect(f.properties.source.license).toBe('CDLA-Permissive-2.0');
    }
  });
  it('rejeita posição fora do bairro, fonte insegura e IDs duplicados', () => {
    const outside = structuredClone(raw);
    outside.features[0].geometry.coordinates = [0, 0];
    expect(placesSchema.safeParse(outside).success).toBe(false);
    const unsafe = structuredClone(raw);
    unsafe.features[0].properties.source.url = 'javascript:alert(1)';
    expect(placesSchema.safeParse(unsafe).success).toBe(false);
    const duplicate = structuredClone(raw);
    duplicate.features.push(duplicate.features[0]);
    expect(placesSchema.safeParse(duplicate).success).toBe(false);
  });
  it('não cria abrigos e bancos quando o cadastro indica ausência', () => {
    const places = placesSchema.parse(raw).features;
    const stop = places.find(
      (p) =>
        p.properties.category === 'onibus' &&
        p.properties.shelter === false &&
        p.properties.bench === false,
    )!;
    expect(streetFurniture([stop]).features).toHaveLength(2); // poste e placa simbólicos
    const shelter = places.find(
      (p) =>
        p.properties.category === 'onibus' &&
        p.properties.shelter &&
        p.properties.bench,
    )!;
    expect(streetFurniture([shelter]).features).toHaveLength(6);
  });
  it('cria somente um link externo do Google com coordenadas da fonte independente', () => {
    const swift = placesSchema
      .parse(raw)
      .features.find((p) => p.properties.name === 'Swift')!;
    const url = new URL(googleMapsLink(swift));
    expect(url.searchParams.get('query')).toBe(
      `${swift.geometry.coordinates[1]},${swift.geometry.coordinates[0]}`,
    );
    expect(swift.properties.evidence[0].note).toContain('não certifica');
  });
});
const weather = () => ({
  latitude: -23.515,
  longitude: -46.8,
  utc_offset_seconds: -10800,
  timezone: 'America/Sao_Paulo',
  current_units: { temperature_2m: '°C', time: 'unixtime' },
  current: {
    time: Math.floor(Date.now() / 1000),
    temperature_2m: 23.5,
    apparent_temperature: 24,
    relative_humidity_2m: 65,
    weather_code: 3,
    is_day: 1,
  },
  daily: {
    time: [Math.floor(Date.now() / 1000)],
    temperature_2m_max: [27],
    temperature_2m_min: [18],
  },
});
describe('tempo regional sem valores fabricados', () => {
  it('valida unidade, datas e temperaturas coerentes', () => {
    expect(weatherSchema.safeParse(weather()).success).toBe(true);
    const wrong = weather();
    wrong.current_units.temperature_2m = '°F';
    expect(weatherSchema.safeParse(wrong).success).toBe(false);
    const missing = weather();
    (missing.current as any).temperature_2m = null;
    expect(weatherSchema.safeParse(missing).success).toBe(false);
    const bad = weather();
    bad.daily.temperature_2m_min = [40];
    expect(weatherSchema.safeParse(bad).success).toBe(false);
  });
  it('identifica dados antigos e futuros e usa horário de São Paulo', () => {
    const data = weatherSchema.parse(weather());
    expect(weatherIsStale(data)).toBe(false);
    expect(
      weatherIsStale(data, data.current.time * 1000 + 61 * 60 * 1000),
    ).toBe(true);
    expect(
      weatherIsStale(data, data.current.time * 1000 - 20 * 60 * 1000),
    ).toBe(true);
    expect(weatherTime(Date.UTC(2026, 11, 4, 15, 0) / 1000)).toContain('12:00');
    expect(weatherDescription(95)).toBe('Trovoadas');
  });
});
