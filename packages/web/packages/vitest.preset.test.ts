import { mkdirSync, mkdtempSync, rmSync, symlinkSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join } from 'node:path'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { installedPackageDir, packageDedupe, resolveDedupe } from './vitest.preset'

// adhintegrations' and adhfeatures' packages/web/packages/vitest.preset.test.ts are
// the same file: they pin the shared dedupe block both presets carry.

let root: string

function writePackage(dir: string, manifest: Record<string, unknown>) {
  mkdirSync(dir, { recursive: true })
  writeFileSync(join(dir, 'package.json'), JSON.stringify(manifest))
}

/** A library installed at `<dir>/node_modules/<name>`, React-bound when `react` is set. */
function install(dir: string, name: string, opts: { react?: boolean } = {}) {
  writePackage(join(dir, 'node_modules', name), {
    name,
    ...(opts.react ? { peerDependencies: { react: '^19.0.0' } } : {}),
  })
}

/**
 * The libraries these fixtures install. `installedPackageDir` walks up to the
 * filesystem root, so a copy of one above the temp dir (TMPDIR inside a workspace)
 * would be found where a test expects none.
 */
const FIXTURE_LIBRARIES = [
  '@base-ui/react',
  'lucide-react',
  'clsx',
  'dev-only-react-lib',
  'half-installed',
  'local-lib',
  'tailwind-merge',
]

beforeEach(() => {
  root = mkdtempSync(join(tmpdir(), 'vitest-preset-'))
  for (const name of FIXTURE_LIBRARIES) {
    const above = installedPackageDir(dirname(root), name)
    if (above) {
      throw new Error(
        `vitest.preset.test: ${name} resolves from above the fixture root (${above}), so ` +
          `the fixtures are not isolated. Point TMPDIR outside any node_modules tree.`,
      )
    }
  }
})

afterEach(() => {
  rmSync(root, { recursive: true, force: true })
  vi.restoreAllMocks()
})

describe('packageDedupe', () => {
  it('always dedupes react and react-dom', () => {
    const pkg = join(root, 'pkg')
    writePackage(pkg, {})
    expect(packageDedupe(pkg)).toEqual({ dedupe: ['react', 'react-dom'], missing: [] })
  })

  it('never dedupes a family package declared both as a semver peer and as a link: devDependency', () => {
    const pkg = join(root, 'pkg')
    const sdk = join(root, 'external', 'auth')
    writePackage(sdk, { name: '@adh-sdk/auth' })
    writePackage(pkg, {
      peerDependencies: { '@adh-sdk/auth': '^0.1.1', 'local-lib': '^1.0.0' },
      devDependencies: { '@adh-sdk/auth': `link:${sdk}`, 'local-lib': 'link:../local-lib' },
    })
    mkdirSync(join(pkg, 'node_modules', '@adh-sdk'), { recursive: true })
    symlinkSync(sdk, join(pkg, 'node_modules', '@adh-sdk', 'auth'))
    install(pkg, 'local-lib', { react: true })
    expect(packageDedupe(pkg).dedupe).toEqual(['react', 'react-dom'])
  })

  it('never dedupes a family package declared only as a peer', () => {
    const pkg = join(root, 'pkg')
    writePackage(pkg, { peerDependencies: { '@adh-sdk/foo': '^0.1.0' } })
    install(pkg, '@adh-sdk/foo', { react: true })
    expect(packageDedupe(pkg).dedupe).toEqual(['react', 'react-dom'])
  })

  it('never dedupes file:, portal: or non-string specifiers, and does not throw on them', () => {
    const pkg = join(root, 'pkg')
    writePackage(pkg, {
      dependencies: { 'by-file': 'file:../by-file', 'by-portal': 'portal:../by-portal' },
      devDependencies: { odd: { version: '1.0.0' } },
    })
    for (const name of ['by-file', 'by-portal', 'odd']) install(pkg, name, { react: true })
    expect(packageDedupe(pkg).dedupe).toEqual(['react', 'react-dom'])
  })

  it('dedupes only React-bound libraries, never tooling, @types or React-free ones', () => {
    const pkg = join(root, 'pkg')
    writePackage(pkg, {
      dependencies: { 'lucide-react': '^1.0.0', 'tailwind-merge': '^3.0.0' },
      devDependencies: {
        '@types/react': '19.2.18',
        typescript: '^5.7.2',
        tsup: '^8.3.5',
        vitest: '^4.1.12',
        jsdom: '^29.0.2',
      },
    })
    install(pkg, 'lucide-react', { react: true })
    for (const name of ['tailwind-merge', '@types/react', 'typescript', 'tsup', 'vitest', 'jsdom']) {
      install(pkg, name)
    }
    expect(packageDedupe(pkg).dedupe).toEqual(['lucide-react', 'react', 'react-dom'])
  })

  it('finds a library hoisted to a parent node_modules', () => {
    const workspace = join(root, 'web')
    const pkg = join(workspace, 'packages', 'pkg')
    writePackage(pkg, { devDependencies: { 'lucide-react': '^1.0.0' } })
    install(workspace, 'lucide-react', { react: true })
    expect(packageDedupe(pkg).dedupe).toContain('lucide-react')
    expect(installedPackageDir(pkg, 'lucide-react')).toContain(join('node_modules', 'lucide-react'))
  })

  it("adds a linked family package's React-bound libraries the package can resolve, and reports the rest", () => {
    const workspace = join(root, 'web')
    const pkg = join(workspace, 'packages', 'pkg')
    const ui = join(root, 'external', 'adhsdk', 'ui')
    const resource = join(root, 'external', 'adhsdk', 'resource')
    writePackage(resource, {
      name: '@adh-sdk/resource',
      dependencies: { '@adh-sdk/ui': 'workspace:*', '@base-ui/react': '^1.0.0' },
    })
    writePackage(ui, {
      name: '@adh-sdk/ui',
      dependencies: { 'lucide-react': '^1.0.0', clsx: '^2.0.0' },
      devDependencies: { 'dev-only-react-lib': '^1.0.0' },
    })
    // resource links ui inside the submodule; each submodule package has its own copies.
    mkdirSync(join(resource, 'node_modules', '@adh-sdk'), { recursive: true })
    symlinkSync(ui, join(resource, 'node_modules', '@adh-sdk', 'ui'))
    install(resource, '@base-ui/react', { react: true })
    install(ui, 'lucide-react', { react: true })
    install(ui, 'clsx')
    install(ui, 'dev-only-react-lib', { react: true })

    writePackage(pkg, { devDependencies: { '@adh-sdk/resource': `link:${resource}` } })
    mkdirSync(join(pkg, 'node_modules', '@adh-sdk'), { recursive: true })
    symlinkSync(resource, join(pkg, 'node_modules', '@adh-sdk', 'resource'))
    // lucide-react is hoisted where the package resolves it; @base-ui/react is not.
    install(workspace, 'lucide-react', { react: true })

    expect(packageDedupe(pkg)).toEqual({
      dedupe: ['lucide-react', 'react', 'react-dom'],
      missing: ['@base-ui/react'],
    })
  })

  it('warns about a package.json it cannot parse, naming it, and reads it as declaring nothing', () => {
    const pkg = join(root, 'pkg')
    writePackage(pkg, { dependencies: { 'half-installed': '^1.0.0', 'lucide-react': '^1.0.0' } })
    install(pkg, 'lucide-react', { react: true })
    mkdirSync(join(pkg, 'node_modules', 'half-installed'), { recursive: true })
    writeFileSync(join(pkg, 'node_modules', 'half-installed', 'package.json'), '{"name": "half-')
    const warn = vi.spyOn(console, 'warn').mockImplementation(() => {})
    expect(packageDedupe(pkg).dedupe).toEqual(['lucide-react', 'react', 'react-dom'])
    expect(warn).toHaveBeenCalledOnce()
    expect(warn.mock.calls[0]?.[0]).toContain(join('half-installed', 'package.json'))
  })
})

describe('resolveDedupe', () => {
  it("adds a config's extra names to the computed list rather than replacing it", () => {
    const pkg = join(root, 'pkg')
    writePackage(pkg, {})
    expect(resolveDedupe(pkg, ['zustand'])).toEqual(['react', 'react-dom', 'zustand'])
    expect(resolveDedupe(pkg)).toEqual(['react', 'react-dom'])
  })

  it('warns, naming them, about React-bound libraries the package must declare', () => {
    const pkg = join(root, 'pkg')
    const ui = join(root, 'external', 'ui')
    writePackage(ui, { name: '@adh-sdk/ui', dependencies: { 'lucide-react': '^1.0.0' } })
    install(ui, 'lucide-react', { react: true })
    writePackage(pkg, { devDependencies: { '@adh-sdk/ui': `link:${ui}` } })
    mkdirSync(join(pkg, 'node_modules', '@adh-sdk'), { recursive: true })
    symlinkSync(ui, join(pkg, 'node_modules', '@adh-sdk', 'ui'))
    const warn = vi.spyOn(console, 'warn').mockImplementation(() => {})
    resolveDedupe(pkg)
    expect(warn).toHaveBeenCalledOnce()
    expect(warn.mock.calls[0]?.[0]).toContain('lucide-react')
  })
})
