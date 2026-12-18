import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'
import svgr from 'vite-plugin-svgr'

// API_BASE_URL in frontend/.env is the single place that points the web panel
// at the backend, e.g. http://192.168.1.10:8000. The browser keeps using
// relative URLs (/api/v1, /ws), so the panel works from any device and never
// needs CORS: this dev server forwards those paths to API_BASE_URL.
export default defineConfig(({ mode }) => {
  // '' prefix also loads variables without the VITE_ prefix (API_BASE_URL is server-side only).
  const env = loadEnv(mode, '.', '')
  const apiBaseUrl = (env.API_BASE_URL || 'http://localhost:8000').replace(/\/+$/, '')

  const forward = { target: apiBaseUrl, changeOrigin: true }

  return defineConfig({
    plugins: [
      react(),
      svgr(),
    ],
    server: {
      host: '0.0.0.0',
      port: 5173,
      proxy: {
        '/api': forward,
        '/static': forward,
        '/media': forward,
        '/ws': { target: apiBaseUrl.replace(/^http/, 'ws'), ws: true },
      },
    },
    resolve: {
      alias: {
        '@': '/src',
      },
    },
    build: {
      outDir: 'dist',
      sourcemap: true,
      rollupOptions: {
        output: {
          manualChunks: {
            vendor: ['react', 'react-dom', 'react-router-dom'],
            query: ['@tanstack/react-query'],
          },
        },
      },
    },
  })
})
