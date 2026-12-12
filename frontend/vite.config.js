import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    // any request starting with /api is forwarded to our Flask server
    proxy: { '/api': 'http://127.0.0.1:5000' },
  },
})