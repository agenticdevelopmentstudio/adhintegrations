import { describe, expect, it } from 'vitest'
import { gmailMail, hubMail, INTEGRATION_DESCRIPTORS } from '../index'

describe('built-in descriptors', () => {
  it('gmailMail is the decided Gmail mail descriptor', () => {
    expect(gmailMail).toStrictEqual({
      provider: 'gmail',
      connection: { authMethods: ['oauth'] },
      sync: { location: 'device' },
      operationalUI: true,
      configurationUI: true,
      modelAccess: {
        mcpTools: [
          'mail_list_accounts',
          'mail_list_labels',
          'mail_list_messages',
          'mail_get_message',
          'mail_get_thread',
          'mail_modify_labels',
          'mail_move_messages',
        ],
      },
    })
  })

  it('hubMail is the decided hub mail descriptor, with no modelAccess', () => {
    expect(hubMail).toStrictEqual({
      provider: 'gmail',
      connection: { authMethods: ['oauth'] },
      sync: { location: 'backend' },
      operationalUI: false,
      configurationUI: false,
    })
    expect('modelAccess' in hubMail).toBe(false)
  })

  it('INTEGRATION_DESCRIPTORS is [gmailMail, hubMail]', () => {
    expect(INTEGRATION_DESCRIPTORS).toHaveLength(2)
    expect(INTEGRATION_DESCRIPTORS[0]).toBe(gmailMail)
    expect(INTEGRATION_DESCRIPTORS[1]).toBe(hubMail)
  })
})
