import react from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'

export default defineConfig(({ command }) => ({
  plugins: [react()],

  base: command === 'serve' ? '/' : '/static/frontend/',

  server: {
    host: '127.0.0.1',
    port: 5173,
    strictPort: true,
    cors: true,
  },

  build: {
    outDir: '../../static/frontend',
    emptyOutDir: true,
    manifest: true,
  },

  test: {
    environment: 'jsdom',
    setupFiles: ['./src/tests/setup.js'],
    clearMocks: true,
    restoreMocks: true,
  },
  build: {
    outDir: '../../static/frontend',
    emptyOutDir: true,

    rollupOptions: {
      output: {
        entryFileNames: 'assets/app.js',
        chunkFileNames: 'assets/[name].js',

        assetFileNames: (assetInfo) => {
          if (assetInfo.name?.endsWith('.css')) {
            return 'assets/app.css'
          }

          return 'assets/[name][extname]'
        },
      },
    },
  },
})
