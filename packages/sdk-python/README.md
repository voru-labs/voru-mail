# voru-mail

Python SDK for [Voru Mail](https://voru.org/en) — programmable email inboxes, OTP/magic-link extraction, and PDF OCR.

```bash
pip install voru-mail
```

```python
from voru_mail import VoruMail

client = VoruMail("ab_...", base_url="https://voru.org")
inbox = client.inboxes.create(username="billing")

# Block until an email with an OTP code (numeric or alphanumeric) or magic link arrives
v = client.inboxes.wait_for_verification(inbox["inbox_id"], timeout=60)
code, link = v["code"], v["link"]

# Or wait specifically for a code or link
code = client.inboxes.wait_for_code(inbox["inbox_id"], timeout=60)
link = client.inboxes.wait_for_link(inbox["inbox_id"], timeout=60)

# Or fetch the full message with codes[], links[], extracted_text, and pdf_text
res = client.inboxes.wait_for_message(inbox["inbox_id"], timeout=60)
msg = res["message"]
if msg:
    print(msg["codes"], msg["links"], msg["pdf_text"])
```

## Documentation & Guides

- [Voru Mail Home](https://voru.org/en)
- [API & SDK Documentation](https://voru.org/en/docs)
- [Playwright & E2E OTP Testing Guide](https://voru.org/en/use-cases/playwright-email-testing)
- [Hosted Remote MCP Email Server](https://voru.org/en/use-cases/mcp-email-server)
