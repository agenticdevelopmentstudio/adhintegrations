import { useCallback, useEffect, useSyncExternalStore } from 'react'
import type { CSSProperties, ReactNode } from 'react'

import type { MailBrowserModel, MailBrowserState } from './mail-browser-model'

function useMailState(model: MailBrowserModel): MailBrowserState {
  return useSyncExternalStore(
    useCallback((listener: () => void) => model.subscribe(listener), [model]),
    () => model.state,
    () => model.state,
  )
}

const pane: CSSProperties = { overflowY: 'auto', minHeight: 0 }

// The Desktop defines these variables; the fallbacks keep a host page that does not still showing
// separators, the selected row and error text.
const SEPARATOR = 'var(--desktop-separator, rgba(128, 128, 128, 0.3))'
const SELECTION = 'var(--desktop-selection, rgba(0, 122, 255, 0.18))'
const ERROR = 'var(--desktop-error, #c62828)'

/**
 * The mail browser (part of the `mail-ui` recipe): accounts, the chosen account's messages and the
 * chosen message, side by side. It loads when it first shows. The Email App puts one in each
 * window, and a host page can show one on its own.
 */
export function MailBrowserView({ model }: { model: MailBrowserModel }): ReactNode {
  const state = useMailState(model)
  useEffect(() => {
    void model.reload()
    return () => model.cancel()
  }, [model])

  return (
    <div
      data-testid="mail-browser"
      style={{ display: 'grid', gridTemplateColumns: '200px 320px 1fr', height: '100%', fontSize: 13 }}
    >
      <nav aria-label="Mail accounts" style={{ ...pane, borderRight: `1px solid ${SEPARATOR}`, padding: 8 }}>
        {state.accounts.length === 0 && !state.loading ? (
          <p style={{ opacity: 0.7 }}>No mail accounts are connected. Connect Gmail on the hub to read it here.</p>
        ) : null}
        <ul role="list" style={{ listStyle: 'none', margin: 0, padding: 0 }}>
          {state.accounts.map((account) => (
            <li key={account.id}>
              <button
                type="button"
                aria-current={account.id === state.selectedAccount ? 'true' : undefined}
                onClick={() => void model.selectAccount(account.id)}
                style={rowButton(account.id === state.selectedAccount)}
              >
                {account.email}
              </button>
            </li>
          ))}
        </ul>
      </nav>
      <section aria-label="Messages" style={{ ...pane, borderRight: `1px solid ${SEPARATOR}` }}>
        {state.error ? (
          <p role="alert" style={{ color: ERROR, padding: 8 }}>
            {state.error}
          </p>
        ) : null}
        {state.loading && state.messages.length === 0 ? <p style={{ padding: 8, opacity: 0.7 }}>Loading…</p> : null}
        <ul role="list" style={{ listStyle: 'none', margin: 0, padding: 0 }}>
          {state.messages.map((message) => (
            <li key={message.id}>
              <button
                type="button"
                aria-current={message.id === state.selectedMessageId ? 'true' : undefined}
                onClick={() => void model.selectMessage(message.id)}
                style={{ ...rowButton(message.id === state.selectedMessageId), display: 'block', padding: '8px 10px' }}
              >
                <span style={{ display: 'block', fontWeight: 600 }}>{message.from ?? '(unknown sender)'}</span>
                <span style={{ display: 'block' }}>{message.subject ?? '(no subject)'}</span>
                <span style={{ display: 'block', opacity: 0.7, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                  {message.snippet ?? ''}
                </span>
              </button>
            </li>
          ))}
        </ul>
      </section>
      <article aria-label="Message" style={{ ...pane, padding: 16 }}>
        {state.message ? (
          <>
            <h2 style={{ margin: '0 0 8px', fontSize: 18 }}>{state.message.subject ?? '(no subject)'}</h2>
            <p style={{ margin: '0 0 4px', opacity: 0.8 }}>From: {state.message.from ?? '(unknown sender)'}</p>
            {state.message.to.length > 0 ? (
              <p style={{ margin: '0 0 4px', opacity: 0.8 }}>To: {state.message.to.join(', ')}</p>
            ) : null}
            {state.message.date ? (
              <p style={{ margin: '0 0 12px', opacity: 0.8 }}>{new Date(state.message.date).toLocaleString()}</p>
            ) : null}
            <pre style={{ whiteSpace: 'pre-wrap', fontFamily: 'inherit', margin: 0 }}>
              {state.message.bodyText ?? state.message.snippet ?? ''}
            </pre>
          </>
        ) : (
          <ReaderNotice state={state} />
        )}
      </article>
    </div>
  )
}

function ReaderNotice({ state }: { state: MailBrowserState }): ReactNode {
  switch (state.messageStatus) {
    case 'loading':
      return <p style={{ opacity: 0.6 }}>Loading…</p>
    case 'missing':
      return <p style={{ opacity: 0.6 }}>This message no longer exists.</p>
    case 'failed':
      return (
        <p role="alert" style={{ color: ERROR }}>
          {state.messageError ?? 'This message could not be loaded.'}
        </p>
      )
    default:
      return <p style={{ opacity: 0.6 }}>Select a message to read it.</p>
  }
}

function rowButton(selected: boolean): CSSProperties {
  return {
    width: '100%',
    textAlign: 'left',
    border: 0,
    borderRadius: 6,
    padding: '6px 8px',
    font: 'inherit',
    color: 'inherit',
    cursor: 'pointer',
    background: selected ? SELECTION : 'transparent',
  }
}
