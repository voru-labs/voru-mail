# n8n Workflow Templates for Voru Mail

**English** | [简体中文](README.zh-CN.md)

Ready-to-import **[n8n](https://n8n.io)** workflow templates powered by **[Voru Mail](https://voru.org/en?ref=github)** — programmable real email inboxes with HMAC-signed webhooks, built-in scanned PDF & image OCR (`pdf_text`), stripped reply text (`extracted_text`), OTP/magic-link parsing, and thread-preserving replies.

> **Why Voru Mail with n8n?** Skip Google Cloud Gmail OAuth verification, 7-day refresh-token expiry, IMAP polling loops, and external OCR APIs. Give each workflow its own real mailbox (`*@agent.voru.org` or your custom domain) and receive clean structured JSON on every `message.received` event.
> See the full walkthrough: **[n8n Email Webhooks & Scanned PDF Invoice OCR](https://voru.org/en/use-cases/n8n-pdf-invoice-ocr?ref=github)**.

---

## Included Templates

| # | Workflow JSON | Use Case | Key Features | Credentials Needed |
|---|---|---|---|---|
| 01 | [`01-pdf-invoice-ocr-to-google-sheets.json`](01-pdf-invoice-ocr-to-google-sheets.json) | **PDF Invoice OCR → Google Sheets** | Deduplication (`$getWorkflowStaticData` + Sheet upsert), automatic Voru API OCR fallback (`GET /messages/{id}`), OpenAI JSON extraction + regex fallback, dedicated `Errors` tab logging, auto-label `invoice-processed` | Voru Mail API Key, OpenAI API Key, Google Sheets OAuth2 |
| 02 | [`02-ai-email-support-assistant.json`](02-ai-email-support-assistant.json) | **AI Email Support Assistant (Human-in-the-Loop)** | Uses quote-stripped `extracted_text`, anti-loop `noreply@` guard, AI category/urgency/summary/reply draft, signed Slack/Telegram Approve & Reject links via n8n `Wait` node (24h TTL), thread-preserving `POST .../reply` | Voru Mail API Key, OpenAI API Key, Slack API (or Telegram Bot API) |
| 03 | [`03-email-to-telegram-slack-notification.json`](03-email-to-telegram-slack-notification.json) | **Email Alerts → Telegram & Slack** | Keyword routing (`urgent` → P1, `billing` → P2, `support` → P2, `general` → P3), pre-extracted `summary`, OTP `codes[]` & attachment badges, independent Telegram/Slack channel toggles | Telegram Bot API and/or Slack API |

---

## Workflow Previews

### 01 · PDF Invoice OCR to Google Sheets

**Upgrade for template 01**  Reimport the workflow and subscribe to both message.received and message.ocr_updated. The second event resumes deferred OCR. Each attachment gets its own request. Only high-confidence results supported by the document's vendor, invoice number, currency and total can be posted. Regex fallback is for review only. Check Errors if any attachment needs review. The entire message is held in that case. The new dedupe_key uses organization, vendor and invoice number. Reconcile historical keys before reusing a populated sheet.

![PDF Invoice OCR to Google Sheets](diagrams/01-pdf-invoice-ocr-to-google-sheets.svg)

```mermaid
flowchart LR
    W["Voru Mail Webhook (message.received)"] --> C["Workflow Config"]
    C --> V["Validate, Dedupe & Inspect Invoice"]
    V --> H{"Has PDF or pdf_text?"}
    H -->|Yes| F{"Needs OCR Fetch?"}
    F -->|Yes| API["GET /v1/inboxes/{id}/messages/{mid}"]
    API --> M["Merge OCR Response"] --> P["Build Extraction Prompt"]
    F -->|No| P
    P --> LLM["OpenAI JSON Extraction"] --> PV["Parse & Validate (+ Regex Fallback)"]
    PV --> OK{"Extraction Valid?"}
    OK -->|Yes| GS["Upsert Row to Google Sheets"] --> L["PATCH Label: invoice-processed"]
    OK -->|No| ERR["Format Error Log Row"] --> EGS["Append to Errors Tab"]
    H -->|No| D{"Duplicate or Test Ping?"}
    D -->|Yes| SKIP["Skip Silently"]
    D -->|No| ERR
```

### 02 · AI Email Support Assistant (Human-in-the-Loop)

![AI Email Support Assistant](diagrams/02-ai-email-support-assistant.svg)

```mermaid
flowchart LR
    W["Voru Mail Webhook (message.received)"] --> C["Workflow Config"]
    C --> N["Normalize, Dedupe & Filter Auto-Senders"]
    N --> G{"Process Email?"}
    G -->|No| SKIP["Skip Ignored / Duplicate"]
    G -->|Yes| P["Build Support Triage Prompt"] --> LLM["OpenAI Classify, Summarize & Draft"]
    LLM --> A["Prepare Signed Approve/Reject URLs"] --> CH{"Channel?"}
    CH -->|Telegram| TG["Send Telegram Approval"] --> WAIT["Wait for Human Approval (24h)"]
    CH -->|Slack| SL["Send Slack Approval"] --> WAIT
    WAIT --> VER["Verify Approval Token & Decision"] --> AP{"Approved?"}
    AP -->|Yes| REP["POST /v1/inboxes/{id}/messages/{mid}/reply"]
    AP -->|No| REJ["Draft Rejected or Expired"]
```

### 03 · Email Alerts to Telegram & Slack (Keyword Routing)

![Email Alerts to Telegram and Slack](diagrams/03-email-to-telegram-slack-notification.svg)

```mermaid
flowchart LR
    W["Voru Mail Webhook (message.received)"] --> C["Workflow Config"]
    C --> R["Parse, Dedupe & Keyword Router (Urgent/Billing/Support/General)"]
    R --> G{"Should Notify?"}
    G -->|No| SKIP["Skip Duplicate / Test Ping"]
    G -->|Yes| T{"Telegram Enabled?"}
    G -->|Yes| S{"Slack Enabled?"}
    T -->|Yes| TG["Send Telegram Alert"]
    S -->|Yes| SL["Send Slack Alert"]
```

---

## Step-by-Step Setup

### 1. Import a Template into n8n

1. Open your n8n workspace (Cloud or self-hosted, n8n `v1.x+`).
2. Click **Workflows → Add workflow → ⋮ (top right) → Import from File…**
3. Select one of the `.json` files from this folder (for example, `01-pdf-invoice-ocr-to-google-sheets.json`).
4. Read the colored **Setup Guide** sticky note on the canvas for quick field hints.

### 2. Configure Credentials (Zero Hardcoded Secrets)

None of the workflow files contain API keys, tokens, or chat IDs. Create these credentials in **n8n → Credentials** and attach them to the matching nodes:

| Credential Name in Template | n8n Credential Type | Configuration |
|---|---|---|
| `Voru Mail API Key` | **Header Auth** (`httpHeaderAuth`) | Name: `X-API-Key` · Value: `ab_live_...` (from [voru.org/app/keys](https://voru.org/en?ref=github)) |
| `OpenAI API Key` | **Header Auth** (`httpHeaderAuth`) | Name: `Authorization` · Value: `Bearer sk-...` (also works with OpenAI-compatible gateways via `OPENAI_BASE_URL`) |
| `Google Sheets account` | **Google Sheets OAuth2 API** | Standard n8n Google OAuth connection (Template 01) |
| `Slack API` | **Slack API** (Bot Token) | Bot token with `chat:write` scope invited to your target channels (Templates 02 & 03) |
| `Telegram Bot API` | **Telegram API** | Bot token from `@BotFather` (Templates 02 & 03) |

> **Configuration via `Workflow Config` or Environment Variables**: Each template includes a `Workflow Config` node right after the Webhook trigger. You can either edit values directly in that node or set the corresponding `$env.*` variables (`INVOICE_GOOGLE_SHEET_ID`, `OPENAI_MODEL`, `SLACK_SUPPORT_CHANNEL`, `TELEGRAM_CHAT_ID`, etc.).

### 3. Prepare Google Sheets Columns (Template 01 Only)

Create a Google Sheet with two tabs and add these header rows in Row 1:

- **Tab `Invoices`**:
  `dedupe_key` | `invoice_date` | `due_date` | `vendor` | `invoice_number` | `amount` | `currency` | `sender` | `subject` | `attachments` | `confidence` | `extraction_source` | `processed_at`
- **Tab `Errors`**:
  `logged_at` | `event_id` | `inbox_id` | `message_id` | `sender` | `subject` | `attachments` | `error_reason`

### 4. Register the Webhook in Voru Mail

1. Activate your imported n8n workflow and copy its **Production URL** from the `Voru Mail Webhook` node (e.g. `https://your-n8n.example/webhook/voru-mail/invoice-ocr`).
2. Create an inbox in **[Voru Mail](https://voru.org/en?ref=github)** (e.g. `invoices@agent.voru.org`, `support@agent.voru.org`, or your verified custom domain).
3. Under **Webhooks** in the Voru Mail console—or via the REST API—subscribe to `message.received`:

```bash
curl -X POST https://voru.org/v1/webhooks \
  -H "X-API-Key: $VORU_MAIL_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://your-n8n.example/webhook/voru-mail/invoice-ocr",
    "event_types": ["message.received", "message.ocr_updated"],
    "inbox_ids": ["invoices@agent.voru.org"]
  }'
```

4. Click **Test** in the Voru Mail console (or call `POST /v1/webhooks/{webhook_id}/test`). All three workflows gracefully accept `webhook.test` pings with HTTP `200` and exit cleanly without sending spam alerts or writing error rows.

#### Optional HMAC Signature Verification (`X-AgentBox-Signature`)

Voru Mail signs every webhook request with HMAC-SHA256 using your webhook's `secret` and sends:
- `X-AgentBox-Event`: `message.received` (or `webhook.test`)
- `X-AgentBox-Signature`: lowercase hex HMAC-SHA256 of the raw JSON body

All three templates include optional built-in signature verification. To enforce it on self-hosted n8n:
1. Set `VORU_WEBHOOK_SECRET=<your webhook secret>` in your n8n environment.
2. Enable Node's built-in crypto module: `NODE_FUNCTION_ALLOW_BUILTIN=crypto`.

---

## Verified Voru Mail Webhook Payload Shape

Every `message.received` delivery from `https://voru.org` matches this schema:

```json
{
  "event_type": "message.received",
  "event_id": "evt_7f4a9c2e1b804d31",
  "message": {
    "message_id": "<inv-2026-8842@billing.acme-cloud.example>",
    "rfc_message_id": "<inv-2026-8842@billing.acme-cloud.example>",
    "inbox_id": "invoices@agent.voru.org",
    "thread_id": "thd_9b1e4a7c2d058f12",
    "from_": "billing@acme-cloud.example",
    "direction": "received",
    "to": ["invoices@agent.voru.org"],
    "subject": "April Cloud Hosting Invoice #INV-2026-8842",
    "summary": "First 1-2 sentences pre-computed by Voru Mail",
    "extracted_text": "Clean latest reply body with quoted history stripped",
    "pdf_text": "Embedded PDF text or RapidOCR text from scanned PDFs & images",
    "codes": [],
    "links": ["https://billing.acme-cloud.example/invoices/INV-2026-8842"],
    "attachments": [
      {
        "attachment_id": "att_3c8e1d9a4f20b715",
        "filename": "INV-2026-8842-scanned.pdf",
        "content_type": "application/pdf",
        "size": 184320
      }
    ]
  }
}
```

---

## Local Testing with Sanitized Sample Payloads

Use the sanitized JSON fixtures in [`sample-payloads/`](sample-payloads/) to test any workflow immediately against n8n's **Test URL** (`/webhook-test/...`):

```bash
# Template 01 — Valid scanned PDF invoice (extracts fields & upserts Google Sheets)
curl -X POST http://localhost:5678/webhook-test/voru-mail/invoice-ocr \
  -H "Content-Type: application/json" \
  -H "X-AgentBox-Event: message.received" \
  -d @sample-payloads/01-pdf-invoice.json

# Template 01 — Re-send the exact same payload to verify duplicate suppression
curl -X POST http://localhost:5678/webhook-test/voru-mail/invoice-ocr \
  -H "Content-Type: application/json" \
  -H "X-AgentBox-Event: message.received" \
  -d @sample-payloads/01-pdf-invoice.json

# Template 01 — Non-PDF email (routes to the Errors tab)
curl -X POST http://localhost:5678/webhook-test/voru-mail/invoice-ocr \
  -H "Content-Type: application/json" \
  -H "X-AgentBox-Event: message.received" \
  -d @sample-payloads/01-non-pdf-email.json

# Template 02 — Customer support reply with quoted history stripped
curl -X POST http://localhost:5678/webhook-test/voru-mail/support-assistant \
  -H "Content-Type: application/json" \
  -H "X-AgentBox-Event: message.received" \
  -d @sample-payloads/02-support-inquiry.json

# Template 03 — Urgent P1 alert with OTP code & action link
curl -X POST http://localhost:5678/webhook-test/voru-mail/email-alerts \
  -H "Content-Type: application/json" \
  -H "X-AgentBox-Event: message.received" \
  -d @sample-payloads/03-urgent-billing-alert.json

# Any template — Voru Mail console webhook.test ping
curl -X POST http://localhost:5678/webhook-test/voru-mail/email-alerts \
  -H "Content-Type: application/json" \
  -H "X-AgentBox-Event: webhook.test" \
  -d @sample-payloads/webhook-test-ping.json
```

---

## Resources

- **[Voru Mail Homepage & 10-Minute Live Sandbox](https://voru.org/en?ref=github)**
- **[Complete REST API & Webhook Reference](https://voru.org/en/docs?ref=github)**
- **[n8n PDF Invoice OCR Guide](https://voru.org/en/use-cases/n8n-pdf-invoice-ocr?ref=github)**
- **[n8n Community Templates Submission Copy](n8n-community-submission.md)**
