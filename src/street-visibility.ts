import * as T from "three";

// Keep original transforms immutable. Compact only the visible instances when
// shadows are off, since off-camera geometry can still cast a visible shadow.
export function staticVisibility(mesh: T.InstancedMesh) {
  if (!mesh.instanceColor || !mesh.count) return;
  mesh.computeBoundingSphere();
  const color = mesh.instanceColor;
  const matrix = mesh.instanceMatrix;
  const transforms = matrix.array.slice(), colors = color.array.slice();
  const m = new T.Matrix4();
  const bounds = Array.from({length:mesh.count}, (_,i) =>
    mesh.geometry.boundingSphere!.clone().applyMatrix4(m.fromArray(transforms,i*16)));
  const original = mesh.count;
  let packed = false;
  mesh.userData.updateVisibility = (frustum: T.Frustum | null) => {
    if (!frustum && !packed) return;
    let count=0;
    for (let i=0; i<original; i++) {
      if (frustum && !frustum.intersectsSphere(bounds[i])) continue;
      for(let k=0;k<16;k++) matrix.array[count*16+k]=transforms[i*16+k];
      for(let k=0;k<3;k++) color.array[count*3+k]=colors[i*3+k];
      count++;
    }
    mesh.count=count;
    packed=!!frustum;
    matrix.needsUpdate=color.needsUpdate=true;
  };
}

export function streetVisibility() {
  const frustum=new T.Frustum(), projection=new T.Matrix4();
  return (scene:T.Scene,camera:T.Camera,economy:boolean) => {
    if(economy) {
      camera.updateMatrixWorld();
      frustum.setFromProjectionMatrix(projection.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));
    }
    for(const child of scene.children) child.userData.updateVisibility?.(economy ? frustum : null);
  };
}
