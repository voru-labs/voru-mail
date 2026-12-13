# voru-mail

TypeScript / JavaScript SDK for [Voru Mail](https://voru.org/en) — programmable email inboxes, OTP/magic-link extraction, and PDF OCR.

```bash
npm install voru-mail
```

```ts
import { VoruMail } from "voru-mail";

const client = new VoruMail("ab_...", "https://voru.org");
const inbox = await client.inboxes.create({ username: "billing" });
const { code, link } = await client.inboxes.waitForVerification(inbox.inbox_id, { timeout: 60 });
// Or call client.inboxes.waitForCode(...) / client.inboxes.waitForLink(...)
```

## Documentation & Guides

- [Voru Mail Home](https://voru.org/en)
- [API & SDK Documentation](https://voru.org/en/docs)
- [Playwright & E2E OTP Testing Guide](https://voru.org/en/use-cases/playwright-email-testing)
- [Hosted Remote MCP Email Server](https://voru.org/en/use-cases/mcp-email-server)
