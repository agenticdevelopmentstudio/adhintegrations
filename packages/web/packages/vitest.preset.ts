import { existsSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { defineConfig } from 'vitest/config'

// Single source of the integration-package vitest config (DRY), mirrored from
// adhsdk's packages/web/packages/features/vitest.preset.ts. Self-contained so
// `pnpm --filter @adh-integrations/<pkg> run test` (cwd = the package) discovers
// src/**/*.test.ts(x). Reuses the workspace-root setup file (packages/web/
// vitest.setup.ts) for its ResizeObserver / localStorage / matchMedia shims (jsdom
// doesn't provide them).
//
// A per-package vitest.config.ts is one line: the default export of
// `integrationVitest()`. Packages that ship no unit tests yet pass
// `{ passWithNoTests: true }` so an empty suite doesn't fail the per-package lane.
//
// `setupFiles` adds a package's OWN setup after the shared one. The root file can
// only reach dependency-free shims: it lives at the workspace root, which has no
// `@adh-integrations/*` in scope, so anything that must reset a package's
// module-scope state has to be imported from inside the package that depends on it.

/** A module resolved into the adhsdk submodule (its sources or its node_modules). */
export const ADHSDK_PATH = /[\\/]external[\\/]adhsdk[\\/]/

/**
 * The directory `integrationVitest()` runs from, checked.
 *
 * Exported so the check can be called with a directory that is NOT this
 * process's cwd (a vitest worker cannot `process.chdir()`).
 *
 * Every path below — `dir: 'src'`, the `../../vitest.setup.ts` setup file — is
 * relative to the cwd, so a run started anywhere but an integration package
 * resolves them against the wrong directory and finds no tests or the wrong setup.
 * Fail here, naming the command that starts in the right place.
 */
export function assertIntegrationPackageDir(packageDir: string): string {
  if (!existsSync(join(packageDir, 'package.json'))) {
    throw new Error(
      `integrationVitest: expected the cwd to be the package being tested, but ` +
        `${packageDir} has no package.json. Run this through the package's own ` +
        `\`test\` script (pnpm --filter <pkg> run test).`,
    )
  }
  return packageDir
}

/**
 * The modules a package's tests must load from the package's own node_modules.
 *
 * React and React DOM, plus every third-party package the package declares. A
 * `link:`ed `@adh-sdk` package's dist imports libraries like `lucide-react`,
 * `next/navigation` and `@base-ui/react`, which resolve by real path into
 * external/adhsdk's node_modules. Several of them ship CommonJS (or a CommonJS
 * shim such as `use-sync-external-store`), and a CommonJS `require('react')` is
 * resolved by Node, so neither `dedupe` on `react` nor inlining reaches it: it
 * loads adhsdk's React next to the package's own, and every hook in it throws
 * "Invalid hook call". Deduping the library itself sends the import to the
 * package's own copy, whose `require('react')` finds the package's React.
 *
 * `link:` and `workspace:` specifiers are left out: those are the packages whose
 * real path is the point.
 */
export function packageDedupe(packageDir: string): string[] {
  const manifest = JSON.parse(readFileSync(join(packageDir, 'package.json'), 'utf8')) as Record<
    string,
    Record<string, string> | undefined
  >
  const names = new Set(['react', 'react-dom'])
  for (const field of ['dependencies', 'peerDependencies', 'devDependencies']) {
    for (const [name, spec] of Object.entries(manifest[field] ?? {})) {
      if (!spec.startsWith('link:') && !spec.startsWith('workspace:')) names.add(name)
    }
  }
  return [...names].sort()
}

export function integrationVitest(
  opts: { passWithNoTests?: boolean; setupFiles?: string[]; dedupe?: string[] } = {},
) {
  // A per-package config is only ever loaded by that package's own `test` script, so
  // cwd IS the package; assert it rather than let a wrong cwd scan the wrong `src`.
  const packageDir = assertIntegrationPackageDir(process.cwd())

  return defineConfig({
    // A `link:`ed `@adh-sdk` package resolves by real path into external/adhsdk, so
    // without this it loads adhsdk's own React (and its own copies of the libraries
    // that import React) next to the package's. See packageDedupe.
    resolve: { dedupe: opts.dedupe ?? packageDedupe(packageDir) },
    test: {
      // `dedupe` only reaches imports Vite transforms. A dependency of a `link:`ed
      // `@adh-sdk` package (`@tanstack/react-query`, `@base-ui/react`, ...) resolves
      // into external/adhsdk's own node_modules, which vitest would externalize and
      // load with Node, so its `import 'react'` would get adhsdk's React. Inlining
      // everything under external/adhsdk puts those imports through the dedupe too.
      server: { deps: { inline: [ADHSDK_PATH] } },
      environment: 'jsdom',
      globals: true,
      setupFiles: ['../../vitest.setup.ts', ...(opts.setupFiles ?? [])],
      dir: 'src',
      passWithNoTests: opts.passWithNoTests ?? false,
    },
  })
}
