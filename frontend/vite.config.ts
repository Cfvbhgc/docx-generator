import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// В деве обращения к /api проксируются на backend (docker-compose или localhost:8000).
// Адрес бэкенда берётся из переменной окружения, по умолчанию — локальный.
const backend = process.env.VITE_BACKEND_URL ?? "http://localhost:8000";

export default defineConfig({
  plugins: [react()],
  server: {
    host: true,
    port: 5173,
    proxy: {
      "/api": { target: backend, changeOrigin: true },
    },
  },
});
