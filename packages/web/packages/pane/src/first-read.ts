// The Integrations pane's first reads — their cache keys and loaders — in one place, so the pane
// and the idle warmer read the same definition and cannot drift apart. (dry)
//
// The pane reads two lists at once: the ecosystem's provider configs and the provider catalog
// (ecosystem-independent). The hub scopes the pane to the workspace's HUB-DATA ecosystem, so
// `warmIntegrations` starts from the bootstrap's hub ecosystem id.

import {
  isForbidden,
  prefetchResourceList,
  type WorkspaceWarmer,
} from "@adh-sdk/data";
import {
  integrationsApi,
  type MaskedProviderConfig,
  type ProviderCatalogEntry,
} from "@adh-integrations/hub-api";

/** The cache key of one ecosystem's provider configs. */
export function integrationConfigsCacheKey(ecosystemId: string | undefined): string {
  return `ecosystem:${ecosystemId ?? ""}:integrations`;
}

/** The cache key of the provider catalog: no scope segment, every ecosystem reads the same rows. */
export const INTEGRATION_PROVIDERS_CACHE_KEY = "integrations:providers";

/**
 * Read one ecosystem's provider configs. The forbidden case is rewritten HERE, because this is the
 * only place still holding the error object — the hook hands back a message, not a throwable. The
 * rewrite keeps `status` on the replacement: `reportUnexpectedAuthError` gates on it (anything
 * under 500 is dropped), so a bare `new Error` would start reporting the 403 the pane has always
 * swallowed.
 */
export async function loadIntegrationConfigs(
  ecosystemId: string | undefined,
): Promise<MaskedProviderConfig[]> {
  if (!ecosystemId) return [];
  try {
    return await integrationsApi.listProviderConfigs(ecosystemId);
  } catch (err) {
    if (!isForbidden(err)) throw err;
    throw Object.assign(new Error("You don't have access to this ecosystem's integrations."), {
      status: 403,
    });
  }
}

/** Read the provider catalog. */
export function loadIntegrationProviders(): Promise<ProviderCatalogEntry[]> {
  return integrationsApi.listProviders();
}

/**
 * Warm the configs and the catalog. The ecosystem is the one `useWorkspaceHubEcosystemId` answers:
 * the hub-data child, else — for a workspace the move has not reached — the default ecosystem.
 * Neither known: nothing to warm. Never throws.
 */
export const warmIntegrations: WorkspaceWarmer = async (ctx) => {
  const ecosystemId = ctx.hubEcosystemId ?? ctx.defaultEcosystemId;
  if (!ecosystemId) return;
  await Promise.all([
    prefetchResourceList(ctx.client, ctx.tenantId, integrationConfigsCacheKey(ecosystemId), () =>
      loadIntegrationConfigs(ecosystemId),
    ),
    prefetchResourceList(
      ctx.client,
      ctx.tenantId,
      INTEGRATION_PROVIDERS_CACHE_KEY,
      loadIntegrationProviders,
    ),
  ]);
};
