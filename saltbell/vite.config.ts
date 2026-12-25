import { defineConfig } from 'vite';

// Relative base, so the build runs from any folder or static host.
export default defineConfig({
  base: './',
  // The one font (21 kB) travels inside the stylesheet, so it cannot arrive late.
  build: { assetsInlineLimit: (f) => f.endsWith('.woff2'), target: 'es2022', chunkSizeWarningLimit: 900 },
});
