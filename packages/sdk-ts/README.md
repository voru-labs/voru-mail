# voru-mail (TypeScript / JavaScript SDK)

Official TypeScript / JavaScript SDK for **[Voru Mail](https://voru.org/en?ref=github)** — programmable real email inboxes, OTP/magic-link extraction, scanned PDF OCR, HMAC webhooks, and multi-tenant Pods.

- **Zero runtime dependencies** (uses native `fetch` on Node.js 18+)
- Full TypeScript definitions (`index.d.ts`) included
- Native ESM (`"type": "module"`)

## Install

```bash
npm install voru-mail
```

## Quickstart

```ts
import { VoruMail } from "voru-mail";

const client = new VoruMail(process.env.VORU_MAIL_API_KEY!, "https://voru.org");
const inbox = await client.inboxes.create({ username: "billing" });

// Wait for an OTP code (numeric or alphanumeric/device code) or magic link
const { code, link, message } = await client.inboxes.waitForVerification(inbox.inbox_id, {
  timeout: 60,
});
console.log({ code, link, pdfText: message?.pdf_text });

// Or wait specifically for a code, link, or filtered message
const otp = await client.inboxes.waitForCode(inbox.inbox_id, { timeout: 60 });
const magicLink = await client.inboxes.waitForLink(inbox.inbox_id, { timeout: 60 });
const next = await client.inboxes.waitForMessage(inbox.inbox_id, {
  timeout: 60,
  fromContains: "billing@",
  includeExisting: false,
});

if (next.message) {
  await client.inboxes.reply(inbox.inbox_id, next.message.message_id, {
    text: "Received, thank you!",
  });
}
```

## Verification and attachment handling

waitForCode returns null when there is no unique code. Inspect the full verification response for candidates and the timeout flag. Code waits prefer the latest matching message. Set the request start time in after, filter by sender and use separate inboxes for parallel requests.

Full messages include ocr_text and ocr_status per attachment. Subscribe to both message.received and message.ocr_updated for deferred OCR. Reconcile updates by message and attachment ID. Review non-ok document statuses before posting invoice data.

## SDK Resources

| Resource | Methods |
|---|---|
| `client.inboxes` | `create`, `list`, `get`, `update`, `delete`, `send`, `messages`, `getMessage`, `getAttachment`, `search`, `reply`, `replyAll`, `forward`, `threads`, `credentials`, `waitForMessage`, `waitForCode`, `waitForLink`, `waitForVerification` |
| `client.threads` | `get(threadId)` |
| `client.drafts` | `create`, `list`, `get`, `update`, `delete`, `send` |
| `client.webhooks` | `create`, `list`, `delete`, `test`, `deliveries`, `replay` |
| `client.pods` | `create`, `list`, `inboxes`, `delete` |
| `client.domains` | `create`, `list`, `verify`, `dnsStatus`, `delete` |
| `client.lists` | `allow`, `block`, `addAllow`, `addBlock`, `removeAllow`, `removeBlock` |

## Documentation & Guides

- [Voru Mail Home & Free 10-Min Sandbox](https://voru.org/en?ref=github)
- [Complete API & SDK Documentation](https://voru.org/en/docs?ref=github)
- [Free OTP & Magic-Link Extraction Lab](https://voru.org/otp?ref=github)
- [Playwright & E2E OTP Testing Guide](https://voru.org/en/use-cases/playwright-email-testing?ref=github)
- [Hosted Remote MCP Email Server](https://voru.org/en/use-cases/mcp-email-server?ref=github)
- [GitHub Examples](https://github.com/voru-labs/voru-mail/tree/main/examples)
