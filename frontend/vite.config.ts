import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";
import cesium from "vite-plugin-cesium-build";

export default defineConfig({
  plugins: [vue(), cesium()],
  server: {
    proxy: {
      "/api": {
        target: process.env.API_URL || "http://backend:8000",
        changeOrigin: true,
      },
    },
  },
});
