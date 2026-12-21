import { sveltekit } from '@sveltejs/kit/vite';
import tailwindcss from '@tailwindcss/vite';
import { defineConfig } from 'vitest/config';

export default defineConfig({
  plugins: [tailwindcss(), sveltekit()],
  server: {
    // In development the browser talks to /api on the dev server, which forwards to FastAPI.
    proxy: { '/api': process.env.API_PROXY_TARGET ?? 'http://localhost:8000' }
  },
  test: { include: ['tests/**/*.test.ts'], environment: 'node' }
});
