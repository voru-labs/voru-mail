# Voru Mail MCP

MCP server for [Voru Mail](https://voru.org/en) — programmable email inboxes, OTP/magic-link extraction, and PDF OCR.

## Hosted Remote MCP (Recommended — zero local install)

Connect Claude Desktop, Cursor, Windsurf, or n8n directly to:

- URL: `https://voru.org/mcp` (or `https://voru.org/v1/mcp`)
- Header: `Authorization: Bearer ab_live_...` (or `X-API-Key: ab_live_...`)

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

## Local stdio MCP (`uvx` / Python)

```bash
uvx voru-mail-mcp
```

Or from source:

```bash
pip install -r requirements.txt
set VORU_MAIL_API_KEY=ab_...
set VORU_MAIL_API=https://voru.org
python server.py
```

## Documentation & Guides

- [Voru Mail Home](https://voru.org/en)
- [API & SDK Documentation](https://voru.org/en/docs)
- [Hosted Remote MCP Email Server Guide](https://voru.org/en/use-cases/mcp-email-server)
