import path from "node:path";
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react-swc";

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
      "three/webgpu": path.resolve(__dirname, "./src/modules/data/kg/no-webgpu.ts"), // see that file
    },
  },
  server: {
    host: true,
    port: 5180,
    proxy: { "/api": "http://127.0.0.1:8945" },
  },
  preview: {
    proxy: { "/api": "http://127.0.0.1:8945" },
  },
});
