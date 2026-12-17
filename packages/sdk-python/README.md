# voru-mail (Python SDK)

Official Python SDK for **[Voru Mail](https://voru.org/en?ref=github)** — programmable real email inboxes, OTP/magic-link extraction, scanned PDF OCR, HMAC webhooks, and multi-tenant Pods.

- Python **3.10+**
- Minimal dependency: `httpx` only
- Supports context manager (`with VoruMail(...) as client:`)

## Install

```bash
pip install voru-mail
```

## Quickstart

```python
import os
from voru_mail import VoruMail

with VoruMail(os.environ["VORU_MAIL_API_KEY"], base_url="https://voru.org") as client:
    inbox = client.inboxes.create(username="billing")

    # Block until an OTP (numeric or alphanumeric/device code) or magic link arrives
    v = client.inboxes.wait_for_verification(inbox["inbox_id"], timeout=60)
    code, link = v["code"], v["link"]

    # Or wait specifically for a code or magic link
    code = client.inboxes.wait_for_code(inbox["inbox_id"], timeout=60)
    link = client.inboxes.wait_for_link(inbox["inbox_id"], timeout=60)

    # Or wait for any inbound message with codes[], links[], extracted_text, and pdf_text
    res = client.inboxes.wait_for_message(
        inbox["inbox_id"],
        timeout=60,
        from_contains="billing@",
    )
    msg = res["message"]
    if msg:
        print(msg["codes"], msg["links"], msg["extracted_text"], msg["pdf_text"])
        client.inboxes.reply(inbox["inbox_id"], msg["message_id"], text="Invoice received, thanks!")
```

## Verification and attachment handling

wait_for_code returns None when there is no unique code. Inspect the full verification response for candidates and the timeout flag. Code waits prefer the latest matching message. Set the request start time in after, filter by sender and use separate inboxes for parallel requests.

Full messages include ocr_text and ocr_status per attachment. Subscribe to both message.received and message.ocr_updated for deferred OCR. Reconcile updates by message and attachment ID. Review non-ok document statuses before posting invoice data.

## SDK Resources

Every method maps directly to the Voru Mail REST API (`/v1/...`):

| Resource | Methods |
|---|---|
| `client.inboxes` | `create`, `list`, `get`, `update`, `delete`, `messages`, `get_message`, `get_attachment`, `search`, `send`, `reply`, `reply_all`, `forward`, `threads`, `credentials`, `wait_for_message`, `wait_for_code`, `wait_for_link`, `wait_for_verification` |
| `client.threads` | `get(thread_id)` |
| `client.drafts` | `create`, `list`, `get`, `update`, `delete`, `send` |
| `client.webhooks` | `create`, `list`, `delete`, `test`, `deliveries`, `replay` |
| `client.pods` | `create`, `list`, `inboxes`, `delete` |
| `client.domains` | `create`, `list`, `verify`, `dns_status`, `delete` |
| `client.lists` | `allow`, `block`, `add_allow`, `add_block`, `remove_allow`, `remove_block` |

## Documentation & Guides

- [Voru Mail Home & Free 10-Min Sandbox](https://voru.org/en?ref=github)
- [Complete API & SDK Documentation](https://voru.org/en/docs?ref=github)
- [Free OTP & Magic-Link Extraction Lab](https://voru.org/otp?ref=github)
- [Playwright & E2E OTP Testing Guide](https://voru.org/en/use-cases/playwright-email-testing?ref=github)
- [Hosted Remote MCP Email Server](https://voru.org/en/use-cases/mcp-email-server?ref=github)
- [GitHub Examples](https://github.com/voru-labs/voru-mail/tree/main/examples)
