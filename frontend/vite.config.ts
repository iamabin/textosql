import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
// Tell Vite how to start, run, and build frontend project.
// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
  },
})
