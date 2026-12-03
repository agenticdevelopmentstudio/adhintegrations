import { afterEach } from 'vitest'
import { getToolkitQueryClient } from '@adh-sdk/data/query'

// Origin: adhsdk's packages/web/packages/data/vitest-setup.ts. The pane reads through
// `useResourceList`/`useResourceItemQuery`, whose query client is MODULE scope and so outlives
// `cleanup()`; empty it between tests.
afterEach(() => getToolkitQueryClient().clear())
