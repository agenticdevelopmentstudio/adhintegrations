
- **Data collected**: Credentials and configuration the operator types, which are sent to the hub through `integrationsApi`. A client secret, an app private key and an API key are write-only and never read back.
- **Storage**: localStorage keeps drafts of unfinished integrations, with every secret blanked. sessionStorage keeps the pending OAuth connect (provider, service type, ecosystem, redirect URI, return address) under the signed state, and a tombstone after it is spent. Nothing else is stored.
- **Transmission**: Only to the hub API through hub-api; the browser is also sent to the provider for OAuth and to Plaid for Link.
- **Retention**: Drafts remain until saved or discarded. The stash is removed once the backend consumed the credential, and the tombstone stays for the browser session.
- **Export**: An export file never holds a secret; it lists the labels of the secrets to re-enter.

