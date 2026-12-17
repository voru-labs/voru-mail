# Voru Mail — Email Inbox API, SDKs & MCP Server

[![PyPI voru-mail](https://img.shields.io/pypi/v/voru-mail?label=pypi%20voru-mail)](https://pypi.org/project/voru-mail/)
[![PyPI voru-mail-mcp](https://img.shields.io/pypi/v/voru-mail-mcp?label=pypi%20voru-mail-mcp)](https://pypi.org/project/voru-mail-mcp/)
[![npm voru-mail](https://img.shields.io/npm/v/voru-mail?label=npm%20voru-mail)](https://www.npmjs.com/package/voru-mail)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Website](https://img.shields.io/badge/Website-voru.org-black)](https://voru.org/en)

**English** | [简体中文](README.zh-CN.md)

Official Python SDK, TypeScript/JavaScript SDK, and MCP server for **[Voru Mail](https://voru.org/en)** — programmable real email inboxes built for **AI agents**, **Playwright / Cypress E2E testing**, and **automation workflows**.

- **Zero-regex verification intake**: extracts numeric OTPs, alphanumeric/device codes (`WDJB-MJHT`), and click-wrapped magic links (SendGrid, AWS SES, Postmark) in one blocking call (`waitForVerification` / `wait_for_verification`).
- **Token-clean threads & PDF OCR**: strips nested reply quotes into `extracted_text` and runs embedded PDF parsing + RapidOCR on scanned PDFs and image attachments (`pdf_text`).
- **Hosted Remote MCP + local stdio**: connect Claude, Cursor, Windsurf, or Claude Code directly to `https://voru.org/mcp`, or run `uvx voru-mail-mcp` locally.
- **Try without signup**: [10-minute live inbox sandbox](https://voru.org/en) and [OTP & Magic-Link Extraction Lab](https://voru.org/otp).

---

**[n8n templates and sample events](examples/n8n/README.md)** · [Invoice workflow](examples/n8n/01-pdf-invoice-ocr-to-google-sheets.json)

SDK 0.3.2 returns no automatic choice for multiple codes. For the invoice workflow subscribe to both message.received and message.ocr_updated. Review unresolved documents in the Errors tab.

## Quickstart

Create a free workspace and scoped API key (`ab_...`) at **[voru.org](https://voru.org/en)**.

### 1. Hosted Remote MCP (Recommended — zero local install)

Connect Claude Desktop, Claude Code, Cursor, Windsurf, or any Streamable HTTP MCP client directly to `https://voru.org/mcp`:

```json
{
  "mcpServers": {
    "voru-mail": {
      "url": "https://voru.org/mcp",
      "headers": {
        "Authorization": "Bearer ab_live_..."
      }
    }
  }
}
```

> Exposes 13 hosted tools: `create_inbox`, `list_inboxes`, `delete_inbox`, `wait_for_verification`, `wait_for_message`, `list_messages`, `get_message`, `send_message`, `reply_message`, `search_messages`, `list_threads`, `get_thread`, and `get_attachment`.

### 2. Local stdio MCP (`uvx` / Python)

For MCP clients that only support local stdio transports:

```bash
uvx voru-mail-mcp
```

```json
{
  "mcpServers": {
    "voru-mail": {
      "command": "uvx",
      "args": ["voru-mail-mcp"],
      "env": {
        "VORU_MAIL_API_KEY": "ab_live_..."
      }
    }
  }
}
```

### 3. Python SDK

```bash
pip install voru-mail
```

```python
import os
from voru_mail import VoruMail

client = VoruMail(os.environ["VORU_MAIL_API_KEY"])
inbox = client.inboxes.create(username="signup-check")

# Wait for an OTP code (numeric or alphanumeric) or magic link
result = client.inboxes.wait_for_verification(inbox["inbox_id"], timeout=60)
print(result["code"], result["link"])
```

### 4. TypeScript / JavaScript SDK

```bash
npm install voru-mail
```

```ts
import { VoruMail } from "voru-mail";

const client = new VoruMail(process.env.VORU_MAIL_API_KEY!);
const inbox = await client.inboxes.create({ username: `e2e-${Date.now()}` });

const { code, link, message } = await client.inboxes.waitForVerification(inbox.inbox_id, {
  timeout: 60,
});
console.log({ code, link, pdfText: message?.pdf_text });
```

---

## Repository Layout

| Path | Package / Purpose | Link |
|---|---|---|
| `packages/sdk-python` | Python SDK (`pip install voru-mail`) | [README](packages/sdk-python/README.md) |
| `packages/sdk-ts` | TypeScript / JS SDK (`npm install voru-mail`) | [README](packages/sdk-ts/README.md) |
| `packages/mcp` | Local stdio MCP proxy (`uvx voru-mail-mcp`) | [README](packages/mcp/README.md) |
| `examples` | Runnable Python, Playwright E2E & MCP configs | [examples/](examples/README.md) |

---

## Documentation & Guides

Full API reference, webhook HMAC verification, custom domain setup, and multi-tenant Pod docs live on **voru.org**:

- [Complete API & SDK Reference](https://voru.org/en/docs)
- [Playwright & Cypress E2E OTP Testing](https://voru.org/en/use-cases/playwright-email-testing)
- [Hosted Remote MCP Email Server for Claude & Cursor](https://voru.org/en/use-cases/mcp-email-server)
- [n8n Email Webhooks & Scanned PDF Invoice OCR](https://voru.org/en/use-cases/n8n-pdf-invoice-ocr)
- [Multi-Tenant SaaS Inboxes (Pods)](https://voru.org/en/use-cases/multi-tenant-agent-inboxes)
- [Free OTP & Magic-Link Extraction Lab](https://voru.org/otp)
- [Pricing & Free Tier Limits](https://voru.org/en/pricing)

---

## License

MIT — see [LICENSE](LICENSE).
