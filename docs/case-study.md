# Business case

An enterprise wants to restrict read, draft and payment requests by agent identity. Payment requests are held for review; no payment is executed.

Signed short-lived JWTs, scoped tool authorization, revocation and separately credentialed review. Shared demo client secret permits choosing either fixture identity; not a production identity provider. No OAuth authorization server, MCP transport, external tool execution or durable audit storage.
