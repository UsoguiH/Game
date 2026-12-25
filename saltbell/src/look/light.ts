import * as THREE from 'three';
import { SUN } from '../render/arena';

/**
 * A sun-side depth map we own, so the fog, the arena and the fighters can all read the same one.
 * One pass fills both a comparison texture and a plain one, which measures how far a caster is from the surface.
 */
export class SunMap {
  readonly camera: THREE.OrthographicCamera;
  readonly target: THREE.WebGLRenderTarget;
  readonly matrix = new THREE.Matrix4();
  constructor(size: number, readonly width: number, height: number, centre: THREE.Vector3, reach: number) {
    this.camera = new THREE.OrthographicCamera(-width / 2, width / 2, height / 2, -height / 2, 0.5, reach * 2);
    this.camera.position.copy(SUN).multiplyScalar(reach).add(centre);
    this.camera.lookAt(centre);
    this.camera.updateMatrixWorld();
    this.matrix.multiplyMatrices(this.camera.projectionMatrix, this.camera.matrixWorldInverse);
    const h = Math.round((size * height) / width);
    this.target = new THREE.WebGLRenderTarget(size, h, { type: THREE.FloatType, format: THREE.RedFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
    const depth = new THREE.DepthTexture(size, h, THREE.UnsignedIntType);
    depth.compareFunction = THREE.LessEqualCompare;
    depth.minFilter = depth.magFilter = THREE.LinearFilter;
    this.target.depthTexture = depth;
  }

  get range(): number { return this.camera.far - this.camera.near; }

  render(gl: THREE.WebGLRenderer, scene: THREE.Scene, depthOnly: THREE.Material | null): void {
    const before = scene.overrideMaterial;
    scene.overrideMaterial = depthOnly;
    gl.setRenderTarget(this.target);
    gl.setClearColor(0xffffff, 1);
    gl.clear();
    gl.render(scene, this.camera);
    gl.setClearColor(0x000000, 1);
    scene.overrideMaterial = before;
    gl.setRenderTarget(null);
  }

  dispose(): void {
    this.target.depthTexture?.dispose();
    this.target.dispose();
  }
}
