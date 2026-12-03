import type { HubMailClient } from '@adh-integrations/hub-mail'
import { expectTypeOf, it } from 'vitest'

import type { DesktopMailClient } from '../mail-browser-model'

it('HubMailClient satisfies DesktopMailClient structurally', () => {
  expectTypeOf<HubMailClient>().toMatchTypeOf<DesktopMailClient>()
})
