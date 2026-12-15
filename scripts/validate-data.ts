import { readFileSync } from 'node:fs';
import { catalogSchema } from '../src/data';
const data = catalogSchema.parse(JSON.parse(readFileSync('public/data/records.geojson', 'utf8')));
console.log(`Catálogo válido: ${data.features.length} registro(s), ${data.features.filter(f => f.geometry).length} geometria(s). Revisão de fonte/licença continua manual.`);
