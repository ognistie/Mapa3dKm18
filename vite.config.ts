import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
export default defineConfig({
  server:{proxy:{'/api':'http://127.0.0.1:8787'}},
  plugins: [react()],
  optimizeDeps: {
    include: [
      'three','three/examples/jsm/loaders/GLTFLoader.js',
      'three/examples/jsm/geometries/RoundedBoxGeometry.js',
      'three/examples/jsm/utils/BufferGeometryUtils.js',
    ],
  },
  build: { chunkSizeWarningLimit: 1100 },
});
