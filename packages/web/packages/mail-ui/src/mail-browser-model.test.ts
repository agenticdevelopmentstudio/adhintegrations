import { describe, expect, it } from 'vitest'

import { MailBrowserModel } from './mail-browser-model'
import type { DesktopMailClient, DesktopMailMessage, DesktopMailMessageSummary } from './mail-browser-model'

function summary(id: string, account: string): DesktopMailMessageSummary {
  return { id, account, from: 'a@example.com', subject: `Subject ${id}`, snippet: null, date: null }
}

function fakeClient(overrides: Partial<DesktopMailClient> = {}): DesktopMailClient & { refreshes: number } {
  const client = {
    refreshes: 0,
    async refresh(): Promise<void> {
      client.refreshes += 1
    },
    async accounts() {
      return [
        { id: 'acct-1', email: 'one@example.com', status: 'active', lastError: null },
        { id: 'acct-2', email: 'two@example.com', status: 'active', lastError: null },
      ]
    },
    async messages(account: string) {
      return [summary(`${account}-m1`, account), summary(`${account}-m2`, account)]
    },
    async message(account: string, id: string): Promise<DesktopMailMessage | null> {
      return { ...summary(id, account), to: ['me@example.com'], bodyText: `Body of ${id}` }
    },
    ...overrides,
  }
  return client
}

describe('MailBrowserModel', () => {
  it('reloads: refresh, accounts, first account, its messages', async () => {
    const client = fakeClient()
    const model = new MailBrowserModel(client)
    await model.reload()
    expect(client.refreshes).toBe(1)
    expect(model.state.selectedAccount).toBe('acct-1')
    expect(model.state.messages.map((m) => m.id)).toEqual(['acct-1-m1', 'acct-1-m2'])
    expect(model.state.loading).toBe(false)
    expect(model.state.error).toBeNull()
  })

  it('selects an account and a message', async () => {
    const model = new MailBrowserModel(fakeClient())
    await model.reload()
    await model.selectAccount('acct-2')
    expect(model.state.messages[0]?.id).toBe('acct-2-m1')
    await model.selectMessage('acct-2-m2')
    expect(model.state.message?.bodyText).toBe('Body of acct-2-m2')
  })

  it('marks a message missing when message() resolves to null', async () => {
    const model = new MailBrowserModel(fakeClient({ message: async () => null }))
    await model.reload()
    const pending = model.selectMessage('acct-1-m1')
    expect(model.state.messageStatus).toBe('loading')
    await pending
    expect(model.state.selectedMessageId).toBe('acct-1-m1')
    expect(model.state.message).toBeNull()
    expect(model.state.messageStatus).toBe('missing')
  })

  it('marks a message failed, with the reason, when message() rejects', async () => {
    const model = new MailBrowserModel(fakeClient({ message: async () => Promise.reject(new Error('Gone away')) }))
    await model.reload()
    await model.selectMessage('acct-1-m1')
    expect(model.state.messageStatus).toBe('failed')
    expect(model.state.messageError).toBe('Gone away')
    await model.selectMessage(null)
    expect(model.state.messageStatus).toBe('idle')
    expect(model.state.messageError).toBeNull()
  })

  it('retries the same account after its messages failed to load', async () => {
    let failing = true
    const client = fakeClient({
      messages: async (account: string) => {
        if (account === 'acct-2' && failing) throw new Error('Mailbox offline')
        return [summary(`${account}-m1`, account)]
      },
    })
    const model = new MailBrowserModel(client)
    await model.reload()
    await model.selectAccount('acct-2')
    expect(model.state.error).toBe('Mailbox offline')
    expect(model.state.messages).toEqual([])
    failing = false
    await model.selectAccount('acct-2')
    expect(model.state.error).toBeNull()
    expect(model.state.messages.map((m) => m.id)).toEqual(['acct-2-m1'])
  })

  it('does not reload the current account when it loaded cleanly', async () => {
    let calls = 0
    const model = new MailBrowserModel(
      fakeClient({
        messages: async (account: string) => {
          calls += 1
          return [summary(`${account}-m1`, account)]
        },
      }),
    )
    await model.reload()
    await model.selectAccount('acct-1')
    expect(calls).toBe(1)
  })

  it('keeps the selected account across reloads', async () => {
    const model = new MailBrowserModel(fakeClient())
    await model.reload()
    await model.selectAccount('acct-2')
    await model.reload()
    expect(model.state.selectedAccount).toBe('acct-2')
  })

  it('asks for sign-in on 401 and reports other errors', async () => {
    const unauthorized = Object.assign(new Error('nope'), { status: 401 })
    const model = new MailBrowserModel(fakeClient({ accounts: async () => Promise.reject(unauthorized) }))
    await model.reload()
    expect(model.state.error).toBe('Sign in again to read your mail.')
    const broken = new MailBrowserModel(fakeClient({ accounts: async () => Promise.reject(new Error('Server down')) }))
    await broken.reload()
    expect(broken.state.error).toBe('Server down')
  })

  it('never lets a slow answer overwrite a newer one', async () => {
    let releaseSlow: () => void = () => {}
    const client = fakeClient({
      messages: async (account: string) => {
        if (account === 'acct-1') await new Promise<void>((resolve) => (releaseSlow = resolve))
        return [summary(`${account}-only`, account)]
      },
    })
    const model = new MailBrowserModel(client)
    const first = model.reload()
    await new Promise((resolve) => setTimeout(resolve, 0))
    await model.selectAccount('acct-2')
    releaseSlow()
    await first
    expect(model.state.selectedAccount).toBe('acct-2')
    expect(model.state.messages.map((m) => m.id)).toEqual(['acct-2-only'])
  })

  it('notifies subscribers', async () => {
    const model = new MailBrowserModel(fakeClient())
    let calls = 0
    const unsubscribe = model.subscribe(() => (calls += 1))
    await model.reload()
    unsubscribe()
    expect(calls).toBeGreaterThan(0)
  })
})
