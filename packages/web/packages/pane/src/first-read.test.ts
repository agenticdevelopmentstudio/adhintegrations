// @vitest-environment jsdom
//
// The Integrations warmer writes the exact keys the pane reads — the hub ecosystem's configs and
// the provider catalog — falls back to the default ecosystem the way the hub's hook does, skips a
// workspace with neither, and never throws on a failing loader.
import { afterEach, describe, expect, it, vi } from "vitest";

vi.mock("@adh-integrations/hub-api", () => ({
  integrationsApi: { listProviderConfigs: vi.fn(), listProviders: vi.fn() },
}));

import { resourceListQueryKey, type WorkspaceWarmContext } from "@adh-sdk/data";
import { getToolkitQueryClient } from "@adh-sdk/data/query";
import { integrationsApi } from "@adh-integrations/hub-api";
import {
  INTEGRATION_PROVIDERS_CACHE_KEY,
  integrationConfigsCacheKey,
  warmIntegrations,
} from "./first-read";

const client = getToolkitQueryClient();
const ctx = (
  defaultEcosystemId: string | null,
  hubEcosystemId: string | null,
): WorkspaceWarmContext => ({
  client,
  tenantId: "t1",
  slug: "acme",
  defaultEcosystemId,
  hubEcosystemId,
});

afterEach(() => {
  client.clear();
  vi.clearAllMocks();
});

describe("warmIntegrations", () => {
  it("writes the configs and the catalog the pane reads, scoped to the hub ecosystem", async () => {
    vi.mocked(integrationsApi.listProviderConfigs).mockResolvedValue([{ id: "cfg-1" }] as never);
    vi.mocked(integrationsApi.listProviders).mockResolvedValue([{ id: "github" }] as never);

    await warmIntegrations(ctx("eco-default", "eco-hub"));

    expect(integrationConfigsCacheKey("eco-hub")).toBe("ecosystem:eco-hub:integrations");
    expect(
      client.getQueryData(resourceListQueryKey("t1", "ecosystem:eco-hub:integrations")),
    ).toEqual([{ id: "cfg-1" }]);
    expect(
      client.getQueryData(resourceListQueryKey("t1", INTEGRATION_PROVIDERS_CACHE_KEY)),
    ).toEqual([{ id: "github" }]);
    expect(integrationsApi.listProviderConfigs).toHaveBeenCalledWith("eco-hub");
  });

  it("falls back to the default ecosystem when the workspace has no hub ecosystem", async () => {
    vi.mocked(integrationsApi.listProviderConfigs).mockResolvedValue([] as never);
    vi.mocked(integrationsApi.listProviders).mockResolvedValue([] as never);

    await warmIntegrations(ctx("eco-default", null));

    expect(integrationsApi.listProviderConfigs).toHaveBeenCalledWith("eco-default");
    expect(
      client.getQueryData(resourceListQueryKey("t1", "ecosystem:eco-default:integrations")),
    ).toEqual([]);
  });

  it("does nothing when the workspace has no ecosystem", async () => {
    await warmIntegrations(ctx(null, null));

    expect(integrationsApi.listProviderConfigs).not.toHaveBeenCalled();
    expect(integrationsApi.listProviders).not.toHaveBeenCalled();
    expect(client.getQueryCache().getAll()).toHaveLength(0);
  });

  it("never throws when a loader fails, and leaves no failed entry behind", async () => {
    vi.mocked(integrationsApi.listProviderConfigs).mockRejectedValue(new Error("boom"));
    vi.mocked(integrationsApi.listProviders).mockRejectedValue(new Error("boom"));

    await expect(warmIntegrations(ctx("eco-default", "eco-hub"))).resolves.toBeUndefined();
    expect(
      client.getQueryState(resourceListQueryKey("t1", "ecosystem:eco-hub:integrations")),
    ).toBeUndefined();
    expect(
      client.getQueryState(resourceListQueryKey("t1", INTEGRATION_PROVIDERS_CACHE_KEY)),
    ).toBeUndefined();
  });
});
