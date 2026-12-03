import type { IntegrationDescriptor } from './integration-descriptor'

/**
 * Gmail mail on the device: on-device Google OAuth, device-side sync, the mail
 * browser, Gmail settings, and the mail MCP tools (adhsdk
 * `Integrations/MCP/MailToolSource.swift`), in that source's order.
 */
export const gmailMail: IntegrationDescriptor = {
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
}

/** Mail through the hub: the hub's Gmail connection, synced by the backend. */
export const hubMail: IntegrationDescriptor = {
  provider: 'gmail',
  connection: { authMethods: ['oauth'] },
  sync: { location: 'backend' },
  operationalUI: false,
  configurationUI: false,
}

/** Every descriptor this package ships. */
export const INTEGRATION_DESCRIPTORS: readonly IntegrationDescriptor[] = [gmailMail, hubMail]
