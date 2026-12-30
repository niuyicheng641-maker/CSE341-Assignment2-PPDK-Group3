import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";

// The browser only calls the REST API (/api). A development proxy avoids CORS
// while keeping all authentication and authorization checks on the backend.
export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5173,
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
      },
    },
  },
});
