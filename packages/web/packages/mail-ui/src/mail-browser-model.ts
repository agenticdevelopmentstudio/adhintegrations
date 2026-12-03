/** One mail account, as the Email App lists it. Matches @adh-integrations/hub-mail's `HubMailAccount`. */
export interface DesktopMailAccount {
  readonly id: string
  readonly email: string
  readonly status: string
  readonly lastError: string | null
}

/** A message as the mailbox list shows it. Matches @adh-integrations/hub-mail's `HubMailMessageSummary`. */
export interface DesktopMailMessageSummary {
  readonly id: string
  readonly account: string
  readonly from: string | null
  readonly subject: string | null
  readonly snippet: string | null
  readonly date: string | null
}

export interface DesktopMailMessage extends DesktopMailMessageSummary {
  readonly to: readonly string[]
  readonly bodyText: string | null
}

/**
 * The reads the Email App needs. `@adh-integrations/hub-mail`'s `HubMailClient` satisfies it structurally, so the
 * Desktop takes no dependency on it; any other mail source can stand in.
 */
export interface DesktopMailClient {
  accounts(): Promise<readonly DesktopMailAccount[]>
  messages(account: string, limit?: number): Promise<readonly DesktopMailMessageSummary[]>
  message(account: string, id: string): Promise<DesktopMailMessage | null>
  refresh(): Promise<void>
}

/**
 * Where the chosen message's load stands: `idle` (none chosen), `loading`, `loaded`, `missing`
 * (the client answered null: it no longer exists) or `failed` (`messageError` says why).
 */
export type MailMessageStatus = 'idle' | 'loading' | 'loaded' | 'missing' | 'failed'

export interface MailBrowserState {
  readonly loading: boolean
  readonly error: string | null
  readonly accounts: readonly DesktopMailAccount[]
  readonly selectedAccount: string | null
  readonly messages: readonly DesktopMailMessageSummary[]
  readonly selectedMessageId: string | null
  readonly message: DesktopMailMessage | null
  readonly messageStatus: MailMessageStatus
  readonly messageError: string | null
}

export const INITIAL_MAIL_BROWSER_STATE: MailBrowserState = Object.freeze({
  loading: false,
  error: null,
  accounts: Object.freeze([]),
  selectedAccount: null,
  messages: Object.freeze([]),
  selectedMessageId: null,
  message: null,
  messageStatus: 'idle',
  messageError: null,
})

export const MAIL_BROWSER_PAGE_SIZE = 200

/**
 * One window's mail browser: accounts, the selected account's messages, the selected
 * message. Each load supersedes the one before it, so a slow answer never overwrites a newer
 * one. List errors land in `state.error` and the chosen message's in `state.messageError`; nothing
 * is thrown to the caller.
 */
export class MailBrowserModel {
  readonly #client: DesktopMailClient
  readonly #listeners = new Set<() => void>()
  #state: MailBrowserState = INITIAL_MAIL_BROWSER_STATE
  #listGeneration = 0
  #messageGeneration = 0

  constructor(client: DesktopMailClient) {
    this.#client = client
  }

  get state(): MailBrowserState {
    return this.#state
  }

  subscribe(listener: () => void): () => void {
    this.#listeners.add(listener)
    return () => {
      this.#listeners.delete(listener)
    }
  }

  /** Pulls what changed, then reloads accounts and the selected account's messages. */
  async reload(): Promise<void> {
    const generation = ++this.#listGeneration
    this.#set({ loading: true, error: null })
    try {
      await this.#client.refresh()
      const accounts = await this.#client.accounts()
      if (generation !== this.#listGeneration) return
      const selectedAccount =
        this.#state.selectedAccount !== null && accounts.some((account) => account.id === this.#state.selectedAccount)
          ? this.#state.selectedAccount
          : (accounts[0]?.id ?? null)
      this.#set({ accounts, selectedAccount })
      await this.#loadMessages(generation, selectedAccount)
    } catch (error) {
      if (generation === this.#listGeneration) this.#set({ loading: false, error: describe(error) })
    }
  }

  /** Chooses an account and loads its messages. Choosing the current one again retries only after a failed load. */
  async selectAccount(account: string): Promise<void> {
    if (account === this.#state.selectedAccount && this.#state.error === null) return
    const generation = ++this.#listGeneration
    this.#messageGeneration += 1
    this.#set({ selectedAccount: account, messages: [], ...NO_MESSAGE, loading: true, error: null })
    try {
      await this.#loadMessages(generation, account)
    } catch (error) {
      if (generation === this.#listGeneration) this.#set({ loading: false, error: describe(error) })
    }
  }

  async selectMessage(id: string | null): Promise<void> {
    const generation = ++this.#messageGeneration
    const account = this.#state.selectedAccount
    if (id === null || account === null) {
      this.#set({ ...NO_MESSAGE, selectedMessageId: id })
      return
    }
    this.#set({ selectedMessageId: id, message: null, messageStatus: 'loading', messageError: null })
    try {
      const message = await this.#client.message(account, id)
      if (generation === this.#messageGeneration) this.#set({ message, messageStatus: message ? 'loaded' : 'missing' })
    } catch (error) {
      if (generation === this.#messageGeneration) this.#set({ messageStatus: 'failed', messageError: describe(error) })
    }
  }

  /** Stops every load in flight from landing (the window closed or a refresh replaced it). */
  cancel(): void {
    this.#listGeneration += 1
    this.#messageGeneration += 1
    if (this.#state.loading) this.#set({ loading: false })
    if (this.#state.messageStatus === 'loading') this.#set(NO_MESSAGE)
  }

  async #loadMessages(generation: number, account: string | null): Promise<void> {
    const messages = account === null ? [] : await this.#client.messages(account, MAIL_BROWSER_PAGE_SIZE)
    if (generation !== this.#listGeneration) return
    const keep = this.#state.selectedMessageId !== null && messages.some((m) => m.id === this.#state.selectedMessageId)
    this.#set({ messages, loading: false, ...(keep ? {} : NO_MESSAGE) })
  }

  #set(patch: Partial<MailBrowserState>): void {
    this.#state = { ...this.#state, ...patch }
    for (const listener of [...this.#listeners]) listener()
  }
}

const NO_MESSAGE = {
  selectedMessageId: null,
  message: null,
  messageStatus: 'idle',
  messageError: null,
} as const satisfies Partial<MailBrowserState>

function describe(error: unknown): string {
  if (error instanceof Error) {
    const status = (error as Error & { status?: unknown }).status
    if (status === 401 || status === 403) return 'Sign in again to read your mail.'
    return error.message
  }
  return 'Mail could not be loaded.'
}
