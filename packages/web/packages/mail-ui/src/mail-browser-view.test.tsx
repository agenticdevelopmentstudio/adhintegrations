import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { MailBrowserModel } from './mail-browser-model'
import type { DesktopMailClient, DesktopMailMessage, DesktopMailMessageSummary } from './mail-browser-model'
import { MailBrowserView } from './mail-browser-view'

const summary: DesktopMailMessageSummary = {
  id: 'm1',
  account: 'a1',
  from: 'ann@example.com',
  subject: 'Lunch plans',
  snippet: 'Noon?',
  date: null,
}
const full: DesktopMailMessage = { ...summary, to: ['bob@example.com'], bodyText: 'See you at noon.' }

function fakeClient(overrides: Partial<DesktopMailClient> = {}): DesktopMailClient {
  return {
    accounts: async () => [
      { id: 'a1', email: 'one@example.com', status: 'ok', lastError: null },
      { id: 'a2', email: 'two@example.com', status: 'ok', lastError: null },
    ],
    messages: async (account) => (account === 'a1' ? [summary] : []),
    message: async () => full,
    refresh: async () => {},
    ...overrides,
  }
}

function show(client: DesktopMailClient) {
  render(<MailBrowserView model={new MailBrowserModel(client)} />)
}

describe('MailBrowserView', () => {
  it('says no accounts are connected when accounts() is empty', async () => {
    show(fakeClient({ accounts: async () => [] }))
    expect(await screen.findByText(/No mail accounts are connected/)).toBeTruthy()
  })

  it('lists accounts and marks the clicked one aria-current', async () => {
    show(fakeClient())
    const second = await screen.findByRole('button', { name: 'two@example.com' })
    const first = screen.getByRole('button', { name: 'one@example.com' })
    expect(first.getAttribute('aria-current')).toBe('true')
    fireEvent.click(second)
    await waitFor(() => expect(second.getAttribute('aria-current')).toBe('true'))
    expect(first.getAttribute('aria-current')).toBeNull()
  })

  it('shows the prompt before any message is chosen', async () => {
    show(fakeClient())
    await screen.findByRole('button', { name: /Lunch plans/ })
    expect(screen.getByText('Select a message to read it.')).toBeTruthy()
  })

  it('shows subject, From, To and body after a message click', async () => {
    show(fakeClient())
    fireEvent.click(await screen.findByRole('button', { name: /Lunch plans/ }))
    expect(await screen.findByRole('heading', { name: 'Lunch plans' })).toBeTruthy()
    expect(screen.getByText('From: ann@example.com')).toBeTruthy()
    expect(screen.getByText('To: bob@example.com')).toBeTruthy()
    expect(screen.getByText('See you at noon.')).toBeTruthy()
  })

  it('shows a role=alert error when messages() rejects', async () => {
    show(fakeClient({ messages: async () => Promise.reject(new Error('mailbox unavailable')) }))
    const alert = await screen.findByRole('alert')
    expect(alert.textContent).toContain('mailbox unavailable')
  })

  it('says the message no longer exists when message() resolves to null', async () => {
    show(fakeClient({ message: async () => null }))
    fireEvent.click(await screen.findByRole('button', { name: /Lunch plans/ }))
    expect(await screen.findByText('This message no longer exists.')).toBeTruthy()
    expect(screen.queryByText('Loading…')).toBeNull()
  })

  it('shows the error in the reader when message() rejects', async () => {
    show(fakeClient({ message: async () => Promise.reject(new Error('message unavailable')) }))
    fireEvent.click(await screen.findByRole('button', { name: /Lunch plans/ }))
    const reader = screen.getByRole('article', { name: 'Message' })
    await waitFor(() => expect(reader.textContent).toContain('message unavailable'))
    expect(reader.textContent).not.toContain('Loading…')
  })

  it('gives every --desktop-* colour a fallback for host pages outside the Desktop', async () => {
    const { container } = render(
      <MailBrowserView
        model={new MailBrowserModel(fakeClient({ messages: async () => Promise.reject(new Error('mailbox unavailable')) }))}
      />,
    )
    await screen.findByRole('alert')
    expect(screen.getByRole('button', { name: 'one@example.com' }).getAttribute('aria-current')).toBe('true')
    const styles = [...container.querySelectorAll('[style]')].map((element) => element.getAttribute('style') ?? '')
    const uses = styles.flatMap((style) => style.match(/var\(--desktop-[\w-]+[^)]*\)/g) ?? [])
    expect(uses.some((use) => use.startsWith('var(--desktop-separator'))).toBe(true)
    expect(uses.some((use) => use.startsWith('var(--desktop-selection'))).toBe(true)
    expect(uses.some((use) => use.startsWith('var(--desktop-error'))).toBe(true)
    for (const use of uses) expect(use).toMatch(/^var\(--desktop-[\w-]+,\s*\S/)
  })

  it('cancels the load in flight when it unmounts', async () => {
    let releaseRefresh: () => void = () => {}
    let refreshStarted = false
    const model = new MailBrowserModel(
      fakeClient({
        refresh: () =>
          new Promise<void>((resolve) => {
            refreshStarted = true
            releaseRefresh = resolve
          }),
      }),
    )
    const { unmount } = render(<MailBrowserView model={model} />)
    await waitFor(() => expect(refreshStarted).toBe(true))
    expect(model.state.loading).toBe(true)
    unmount()
    expect(model.state.loading).toBe(false)
    releaseRefresh()
    await new Promise((resolve) => setTimeout(resolve, 0))
    await new Promise((resolve) => setTimeout(resolve, 0))
    expect(model.state.accounts).toEqual([])
    expect(model.state.messages).toEqual([])
  })
})
