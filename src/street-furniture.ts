import { featureCollection, intersect, polygon } from '@turf/turf';
import type { Feature, Polygon, MultiPolygon } from 'geojson';
import { BOUNDARY } from './neighborhood';
import type { Place } from './places';
export function streetFurniture(places: Place[]) {
  const features: Feature<Polygon | MultiPolygon>[] = [];
  function shape(place: Place, dx: number, dy: number, width: number, depth: number, base: number, top: number, color: string) {
    const [lng, lat] = place.geometry.coordinates;
    const ring = [[-width/2,-depth/2],[width/2,-depth/2],[width/2,depth/2],[-width/2,depth/2],[-width/2,-depth/2]].map(([x,y]) => [lng+(x+dx)/102100, lat+(y+dy)/111320]);
    const f = intersect(featureCollection([polygon([ring]), BOUNDARY]));
    if (f) features.push({ ...f, properties: { placeId: place.id, category: place.properties.category, base, top, color, visualOnly: true } });
  }
  for (const place of places) {
    const category = place.properties.category;
    if (!['semaforo','placa','onibus'].includes(category)) continue;
    shape(place,0,0,0.09,0.09,0,category==='semaforo'?3.5:2.6,'#6d7474');
    if (category === 'semaforo') {
      shape(place,0,0,0.32,0.28,2.7,3.6,'#222b2b');
      // All lenses are symbolic. No invented live signal cycle.
      for (const [i,color] of ['#a74e48','#b79542','#4f8666'].entries()) shape(place,0,-0.15,0.19,0.035,3.34-i*0.27,3.52-i*0.27,color);
    } else if (category === 'placa') {
      shape(place,0,0,0.72,0.08,1.9,2.65,place.properties.sign==='PARE'?'#a9433d':'#d6c17a');
    } else {
      shape(place,0,0,0.45,0.07,2,2.65,'#336a8f');
      if (place.properties.shelter) {
        shape(place,0,0.6,3,1.5,2.5,2.65,'#536f75');
        for (const x of [-1.4,1.4]) shape(place,x,1.2,0.08,0.08,0,2.5,'#667779');
      }
      if (place.properties.bench) shape(place,0,0.9,1.6,0.38,0.4,0.48,'#8b7761');
    }
  }
  return featureCollection(features);
}
