import { existsSync, readFileSync, realpathSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { defineConfig } from 'vitest/config'

// Single source of the integration-package vitest config (DRY), mirrored from
// adhsdk's packages/web/packages/features/vitest.preset.ts. The dedupe block (marked
// below) is the same in adhfeatures' packages/web/packages/vitest.preset.ts, and
// vitest.preset.test.ts beside each copy pins its behaviour; change both together.
// Self-contained so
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

// ---------------------------------------------------------------------------
// The dedupe list. adhintegrations' and adhfeatures' packages/web/packages/
// vitest.preset.ts carry this block byte-for-byte (from here to the end of
// `resolveDedupe`); change both together, never one alone.
// ---------------------------------------------------------------------------

/** Name scopes of the family's own packages, which must resolve to their own source. */
export const FAMILY_SCOPES = ['@adh-sdk/', '@adh-integrations/', '@adh-features/'] as const

/** Specifiers that point at a local path: the package's real path is the point. */
const LOCAL_SPEC = /^(link|workspace|file|portal):/

/** The dependency fields a package's runtime imports come from. */
const RUNTIME_FIELDS = ['dependencies', 'peerDependencies', 'optionalDependencies'] as const

/** Every dependency field, including the devDependencies a package's tests run with. */
const ALL_FIELDS = [...RUNTIME_FIELDS, 'devDependencies'] as const

type Manifest = Partial<Record<(typeof ALL_FIELDS)[number], Record<string, unknown>>>

/**
 * `dir`'s package.json. One that cannot be read or parsed (a half-finished install)
 * is warned about, naming the file, and read as declaring nothing: not React-bound,
 * nothing to follow. Without this the config dies loading, with a SyntaxError that
 * names no package.
 */
function readManifest(dir: string): Manifest {
  const file = join(dir, 'package.json')
  try {
    return JSON.parse(readFileSync(file, 'utf8')) as Manifest
  } catch (error) {
    console.warn(
      `vitest.preset: cannot read ${file} (${(error as Error).message}); treating it as ` +
        `declaring no dependencies. Reinstall (pnpm install) if it should.`,
    )
    return {}
  }
}

/** Each name `fields` declare, with every specifier it is declared with. */
function declaredSpecs(manifest: Manifest, fields: readonly (keyof Manifest)[]) {
  const specs = new Map<string, unknown[]>()
  for (const field of fields) {
    for (const [name, spec] of Object.entries(manifest[field] ?? {})) {
      specs.set(name, [...(specs.get(name) ?? []), spec])
    }
  }
  return specs
}

/**
 * A family package, or one whose path is local: by scope, or by a `link:` /
 * `workspace:` / `file:` / `portal:` (or non-string) specifier in ANY field. A
 * name declared both as a semver peer and as a `link:` devDependency is local.
 */
function isLocal(name: string, specs: unknown[]): boolean {
  return (
    FAMILY_SCOPES.some((scope) => name.startsWith(scope)) ||
    specs.some((spec) => typeof spec !== 'string' || LOCAL_SPEC.test(spec))
  )
}

/**
 * Where `name` resolves from `fromDir`, as Node and Vite find it: the first
 * `node_modules/<name>` walking up from `fromDir`, so a hoisted layout (or a copy
 * only in the workspace root's node_modules) is found too. The real path, or
 * `undefined` when nothing there has a package.json.
 */
export function installedPackageDir(fromDir: string, name: string): string | undefined {
  for (let dir = resolve(fromDir); ; dir = dirname(dir)) {
    const candidate = join(dir, 'node_modules', name)
    if (existsSync(join(candidate, 'package.json'))) return realpathSync(candidate)
    if (dirname(dir) === dir) return undefined
  }
}

/** React itself, or a library that imports it (declares `react` / `react-dom`). */
function isReactBound(name: string, dir: string): boolean {
  if (name === 'react' || name === 'react-dom') return true
  const runtime = declaredSpecs(readManifest(dir), RUNTIME_FIELDS)
  return runtime.has('react') || runtime.has('react-dom')
}

/**
 * The modules a package's tests must load from the package's own node_modules.
 *
 * A linked family package (`@adh-sdk/*`, `@adh-integrations/*`) resolves by real
 * path into a submodule, and so do its own imports (`@adh-sdk/ui` ->
 * `lucide-react`, `@base-ui/react`; `@adh-sdk/resource` -> `next/navigation`).
 * Several of those ship CommonJS (or a CommonJS shim such as
 * `use-sync-external-store`), and a CommonJS `require('react')` is resolved by
 * Node, so neither `dedupe` on `react` nor inlining reaches it: it loads the
 * submodule's React next to the package's own, and every hook throws "Invalid
 * hook call" / "Cannot read properties of null (reading 'useContext')". Deduping
 * the library itself sends the import to the package's own copy, whose
 * `require('react')` finds the package's React.
 *
 * So the list is React, React DOM, and every React-bound library (one that
 * declares `react` or `react-dom`) that the package or any family package it
 * links (transitively) declares, provided the package can resolve it. Only
 * React-bound libraries: a library that does not import React needs no single
 * copy, and deduping it would run the submodule's code against the package's
 * version of it. That also keeps out `@types/*` and tooling (`typescript`,
 * `tsup`, `vitest`, `jsdom`). Family and local-path packages are never deduped.
 *
 * `missing` lists the React-bound libraries a linked family package imports that
 * the package cannot resolve: Vite dedupes by resolving from the package root,
 * so those cannot be deduped, and a test that reaches a CommonJS one loads the
 * submodule's React. Declare each as a devDependency of the package.
 */
export function packageDedupe(packageDir: string): { dedupe: string[]; missing: string[] } {
  const dedupe = new Set(['react', 'react-dom'])
  const missing = new Set<string>()
  const consider = (name: string, ownerDir: string) => {
    const installed = installedPackageDir(packageDir, name)
    if (installed) {
      if (isReactBound(name, installed)) dedupe.add(name)
      return
    }
    const ownersCopy = installedPackageDir(ownerDir, name)
    if (ownersCopy && isReactBound(name, ownersCopy)) missing.add(name)
  }

  const visited = new Set<string>()
  const queue: { dir: string; fields: readonly (keyof Manifest)[] }[] = [
    { dir: resolve(packageDir), fields: ALL_FIELDS },
  ]
  for (let next = queue.shift(); next; next = queue.shift()) {
    const { dir, fields } = next
    if (visited.has(dir)) continue
    visited.add(dir)
    for (const [name, specs] of declaredSpecs(readManifest(dir), fields)) {
      if (!isLocal(name, specs)) {
        consider(name, dir)
        continue
      }
      // A linked family package: what it imports at runtime is loaded too.
      if (!FAMILY_SCOPES.some((scope) => name.startsWith(scope))) continue
      const linked = installedPackageDir(dir, name)
      if (linked) queue.push({ dir: linked, fields: RUNTIME_FIELDS })
    }
  }
  return {
    dedupe: [...dedupe].sort(),
    missing: [...missing].filter((name) => !dedupe.has(name)).sort(),
  }
}

/**
 * `resolve.dedupe` for a package: `packageDedupe`'s list plus any `extra` names a
 * package config adds (adding, never replacing, so React stays deduped). Warns,
 * naming them, about React-bound libraries the package must declare.
 */
export function resolveDedupe(packageDir: string, extra: string[] = []): string[] {
  const { dedupe, missing } = packageDedupe(packageDir)
  if (missing.length > 0) {
    console.warn(
      `vitest.preset: ${packageDir} links family packages that import ` +
        `${missing.join(', ')}, which it does not install, so they cannot be deduped ` +
        `and a test that reaches a CommonJS one loads the submodule's React. Declare them as ` +
        `devDependencies of the package.`,
    )
  }
  return [...new Set([...dedupe, ...extra])].sort()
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
    resolve: { dedupe: resolveDedupe(packageDir, opts.dedupe) },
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
