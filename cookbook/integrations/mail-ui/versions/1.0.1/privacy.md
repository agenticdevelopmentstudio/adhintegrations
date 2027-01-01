
- **Data collected**: none by this package; it displays the sender, recipients, subject, snippet, date and body of the customer's mail, and account emails.
- **Storage**: the model holds mail only in memory for the life of the model; nothing is written to storage or cookies.
- **Transmission**: the package makes no network calls itself; the injected `DesktopMailClient` does.
- **Retention**: until the model is discarded or the lists are replaced; `cancel()` does not clear what is already held.

