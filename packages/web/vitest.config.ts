import { defineConfig } from 'vitest/config'

// The workspace root's own tests: the shared presets in packages/ (each package's
// vitest.config.ts covers its own src/). Run by the root `test` script.
export default defineConfig({
  test: {
    include: ['packages/*.test.ts'],
    environment: 'node',
  },
})
