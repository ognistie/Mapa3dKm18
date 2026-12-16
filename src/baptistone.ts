import type { Feature, Polygon } from 'geojson'
import { geo, local } from './walk-world'

// Illustration nested inside the large mapped footprint. The part has no
// separate ground collision or address. No heights were surveyed.
export const referenceSeed = 3167568368
export const section = local([-46.797430105895984,-23.530538769704854])
export const tower = { x:section.x-23, z:section.z-34, w:16, d:17, height:30 }
export function upperFloors(): Feature<Polygon> {
  const {x,z,w,d,height} = tower
  const ring = [[-1,-1],[1,-1],[1,1],[-1,1],[-1,-1]].map(([i,j])=>
    geo({x:x+i*w/2,z:z+j*d/2}))
  return {type:'Feature',geometry:{type:'Polygon',coordinates:[ring]},
    properties:{name:'Volume superior ilustrativo',height, heightSource:'altura e implantação estimadas',
      source:'Composição visual · Alexandre Baptistone',renderAdjustment:'Parte recuada dentro da pegada existente.',
      color:'#e1d9c9',roofColor:'#aaa8a3'}}
}
