import { existsSync, readFileSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { describe, expect, it } from 'vitest'
import { IntegrationsOAuthCallback } from '../IntegrationsOAuthCallback'
import { integrationsSegments, parseIntegrationsPath } from '../parse-path'

const packageRoot = resolve(dirname(fileURLToPath(import.meta.url)), '../..')
const manifest = JSON.parse(readFileSync(resolve(packageRoot, 'package.json'), 'utf8')) as {
  exports: Record<string, string | { development?: string }>
}

/** The on-disk file a subpath export resolves to under `next dev`: its `development` target, or the plain string. */
function sourceTarget(subpath: string): string {
  const entry = manifest.exports[subpath]
  const target = typeof entry === 'string' ? entry : entry?.development
  if (!target) throw new Error(`export ${subpath} has no development or plain target`)
  return resolve(packageRoot, target)
}

describe('package exports', () => {
  it.each(['./parse', './oauth-callback', './sources.css'])('%s points at a file that exists', (subpath) => {
    expect(existsSync(sourceTarget(subpath))).toBe(true)
  })

  it('./parse exposes the server-safe URL grammar', () => {
    expect(parseIntegrationsPath).toBeTypeOf('function')
    expect(integrationsSegments).toBeTypeOf('function')
  })

  it('./oauth-callback exposes IntegrationsOAuthCallback', () => {
    expect(IntegrationsOAuthCallback).toBeTypeOf('function')
  })
})
