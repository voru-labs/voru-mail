"""stdio MCP proxy for Voru Mail -> POST /v1/mcp (offline TOOLS metadata kept for inspection)."""

from __future__ import annotations

import json
import os
import sys

import httpx

BASE = (os.environ.get("VORU_MAIL_API") or os.environ.get("AGENTBOX_API") or "https://voru.org").rstrip("/")
KEY = os.environ.get("VORU_MAIL_API_KEY") or os.environ.get("AGENTBOX_API_KEY") or ""
_HTTP = httpx.Client(headers={"X-API-Key": KEY, "Content-Type": "application/json"}, timeout=30.0)


def _t(name: str, desc: str, props: dict, req: list[str] | None = None) -> dict:
    schema: dict = {"type": "object", "properties": {k: ({"type": v} if isinstance(v, str) else v) for k, v in props.items()}}
    if req:
        schema["required"] = req
    return {"name": name, "description": desc, "inputSchema": schema}


TOOLS = [
    _t("create_inbox", "Create a Voru Mail inbox", {"username": "string", "domain": "string", "display_name": "string", "client_id": "string", "pod_id": "string"}),
    _t("list_inboxes", "List inboxes in the organization", {"pod_id": "string"}),
    _t("delete_inbox", "Delete an inbox", {"inbox_id": "string"}, ["inbox_id"]),
    _t("list_messages", "List recent messages in an inbox (includes codes[], links[], summary, pdf_text)", {"inbox_id": "string", "limit": {"type": "integer", "default": 20}}, ["inbox_id"]),
    _t("get_message", "Fetch a single message by ID (runs attachment OCR if needed)", {"inbox_id": "string", "message_id": "string"}, ["inbox_id", "message_id"]),
    _t("wait_for_message", "Block until a matching email arrives (extracts OTP codes[], links[], pdf_text)", {
        "inbox_id": "string", "timeout": {"type": "integer", "default": 30}, "after": "string",
        "include_existing": {"type": "boolean", "default": False}, "has_code": {"type": "boolean", "default": False},
        "has_link": {"type": "boolean", "default": False}, "has_verification": {"type": "boolean", "default": False},
        "from_contains": "string", "subject_contains": "string",
        "direction": {"type": "string", "default": "received"},
    }, ["inbox_id"]),
    _t("wait_for_verification", "Block until a verification email arrives and return the extracted OTP code (numeric or alphanumeric) and/or magic verification link", {
        "inbox_id": "string", "timeout": {"type": "integer", "default": 30}, "after": "string",
        "include_existing": {"type": "boolean", "default": False}, "from_contains": "string", "subject_contains": "string",
    }, ["inbox_id"]),
    _t("send_message", "Send email from an inbox", {"inbox_id": "string", "to": "string", "subject": "string", "text": "string", "html": "string", "reply_to": "string"}, ["inbox_id", "to", "subject"]),
    _t("reply_message", "Reply to a message in the same thread", {"inbox_id": "string", "message_id": "string", "text": "string", "to": "string"}, ["inbox_id", "message_id", "text"]),
    _t("search_messages", "Full-text search messages in an inbox", {"inbox_id": "string", "q": "string", "limit": {"type": "integer", "default": 20}}, ["inbox_id", "q"]),
    _t("list_threads", "List threads for an inbox", {"inbox_id": "string"}, ["inbox_id"]),
    _t("get_thread", "Get all messages in a conversation thread", {"thread_id": "string"}, ["thread_id"]),
    _t("get_attachment", "Download an attachment (base64 content + metadata)", {"inbox_id": "string", "message_id": "string", "attachment_id": "string"}, ["inbox_id", "message_id", "attachment_id"]),
]


def _forward(msg: dict) -> dict | None:
    method, mid = msg.get("method"), msg.get("id")
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": mid, "result": {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}}, "serverInfo": {"name": "voru-mail-mcp", "version": "0.3.0"}}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    params = msg.get("params") or {}
    args = params.get("arguments") or {}
    timeout = max(30.0, float(args.get("timeout") or 30) + 10.0) if method == "tools/call" and params.get("name") in ("wait_for_message", "wait_for_verification") else 30.0
    r = _HTTP.post(f"{BASE}/v1/mcp", json=msg, timeout=timeout)
    r.raise_for_status()
    return r.json() if r.content else None


def main():
    for line in sys.stdin:
        if not line.strip():
            continue
        msg = json.loads(line)
        mid = msg.get("id")
        try:
            out = _forward(msg)
        except Exception as e:
            out = {"jsonrpc": "2.0", "id": mid, "error": {"code": -32000, "message": str(e)}}
        if out is not None:
            sys.stdout.write(json.dumps(out) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
