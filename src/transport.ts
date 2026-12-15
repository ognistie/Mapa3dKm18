import type { Place } from './places';
import type { Position2 } from './navigation';
export const rail = {
  name: 'Estação Comandante Sampaio',
  address: 'Acesso A · Av. dos Autonomistas, 5100',
  // OSM crossing 12999156250 on the avenue, not a station entrance
  approach: [-46.7955004, -23.5267634] as Position2,
  source:
    'https://trilhos.motiva.com.br/viamobilidade8e9/linha-8---diamante/comandante-sampaio/',
  status: 'https://trilhos.motiva.com.br/viamobilidade8e9/linha-8---diamante/',
  next: 'https://proximotrem.viamobilidade.com.br/',
};
export type Departure = {
  kind: 'programado' | 'previsão' | 'estimativa';
  line: string;
  direction: string;
  serviceDate: string;
  time: string;
  source: string;
  updatedAt: string;
};
export type Board = {
  timezone: 'America/Sao_Paulo';
  departures: Departure[];
  url: string;
  unavailable?: string;
};
export function board(stop: Place): Board {
  if (stop.properties.category !== 'onibus')
    throw Error('Selecione uma parada de ônibus.');
  return {
    timezone: 'America/Sao_Paulo',
    departures: [],
    url: 'https://cmto.com.br/itinerario.php',
    unavailable:
      'Linhas, sentido e lado da via sem confirmação. Programação, previsão e estimativa indisponíveis para esta parada.',
  };
}
