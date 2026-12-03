import { defineConfig, type Options } from 'tsup'
import { preserveDirectivesPlugin } from 'esbuild-plugin-preserve-directives'

// Single source of the integration-package build knowledge (DRY), mirrored from
// adhsdk's packages/web/packages/features/tsup.preset.ts. Every
// @adh-integrations/* package builds the same way — ESM, browser, code
// splitting, directives preserved, and react + the adhsdk packages + the sibling
// @adh-integrations packages + next + lucide-react kept external — differing ONLY
// in which entry points it exposes. A per-package tsup.config.ts is therefore one
// line: the default export of `integrationTsup(entries)`.
//
// Declarations are not emitted here (`dts: false`): each package's `build:types`
// script runs `tsc --emitDeclarationOnly -p tsconfig.build.json` after tsup.
export function integrationTsup(entry: Options['entry']) {
  return defineConfig({
    entry,
    outDir: 'dist',
    format: ['esm'],
    target: 'es2022',
    platform: 'browser',
    sourcemap: true,
    clean: true,
    dts: false,
    bundle: true,
    splitting: true,
    outExtension: () => ({ js: '.js' }),
    // Peer/shared libs stay external so dist imports them (single version, resolved
    // from the consumer) rather than bundling copies: react, the adhsdk toolkit
    // packages, the sibling @adh-integrations packages, next (the host app owns
    // it), and lucide-react.
    external: [/^react/, /^@adh-sdk\//, /^@adh-integrations\//, /^next\//, 'lucide-react'],
    esbuildPlugins: [
      preserveDirectivesPlugin({
        directives: ['use client', 'use server'],
        include: /\.(js|ts|jsx|tsx)$/,
        exclude: /node_modules/,
      }),
    ],
  })
}
