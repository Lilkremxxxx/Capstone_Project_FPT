// three-render-objects (3D graph) imports WebGPURenderer but only uses it when asked (useWebGPU, never set here).
// vite.config.ts points "three/webgpu" at this stub so the ~600 KB WebGPU build stays out of the bundle.
export class WebGPURenderer {
  constructor() {
    throw new Error("WebGPU renderer is not bundled in this app");
  }
}
