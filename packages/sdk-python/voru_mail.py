"""HTTP client for the Voru Mail inbox API (voru.org)."""

from __future__ import annotations

from typing import Any
from urllib.parse import quote, urlencode

import httpx


def _id(value: str) -> str:
    return quote(value, safe="")


class _Res:
    def __init__(self, client: VoruMail):
        self._c = client


class VoruMail:
    def __init__(self, api_key: str, base_url: str = "https://voru.org"):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self._client = httpx.Client(
            base_url=self.base_url,
            headers={"X-API-Key": self.api_key, "Content-Type": "application/json"},
            timeout=30,
        )
        self.inboxes = _Inboxes(self)
        self.threads = _Threads(self)
        self.drafts = _Drafts(self)
        self.pods = _Pods(self)
        self.domains = _Domains(self)
        self.lists = _Lists(self)
        self.webhooks = _Webhooks(self)

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> VoruMail:
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()

    def request(self, method: str, path: str, json: Any = None, *, timeout: float | None = None) -> Any:
        kw: dict[str, Any] = {"json": json}
        if timeout is not None:
            kw["timeout"] = timeout
        r = self._client.request(method, path, **kw)
        if r.status_code >= 400:
            raise RuntimeError(f"{r.status_code}: {r.text}")
        return r.json() if r.content else None


class _Inboxes(_Res):
    def create(self, **kwargs: Any) -> dict: return self._c.request("POST", "/v1/inboxes", kwargs)
    def list(self, pod_id: str | None = None) -> dict: return self._c.request("GET", f"/v1/inboxes?pod_id={_id(pod_id)}" if pod_id else "/v1/inboxes")
    def get(self, inbox_id: str) -> dict: return self._c.request("GET", f"/v1/inboxes/{_id(inbox_id)}")
    def update(self, inbox_id: str, **kwargs: Any) -> dict: return self._c.request("PATCH", f"/v1/inboxes/{_id(inbox_id)}", kwargs)
    def delete(self, inbox_id: str) -> dict: return self._c.request("DELETE", f"/v1/inboxes/{_id(inbox_id)}")
    def threads(self, inbox_id: str) -> dict: return self._c.request("GET", f"/v1/inboxes/{_id(inbox_id)}/threads")
    def credentials(self, inbox_id: str) -> dict: return self._c.request("GET", f"/v1/inboxes/{_id(inbox_id)}/credentials")
    def messages(self, inbox_id: str, limit: int = 20) -> dict: return self._c.request("GET", f"/v1/inboxes/{_id(inbox_id)}/messages?limit={int(limit)}")
    def get_message(self, inbox_id: str, message_id: str) -> dict: return self._c.request("GET", f"/v1/inboxes/{_id(inbox_id)}/messages/{_id(message_id)}")
    def get_attachment(self, inbox_id: str, message_id: str, attachment_id: str) -> dict: return self._c.request("GET", f"/v1/inboxes/{_id(inbox_id)}/messages/{_id(message_id)}/attachments/{_id(attachment_id)}")
    def search(self, inbox_id: str, q: str) -> dict: return self._c.request("GET", f"/v1/inboxes/{_id(inbox_id)}/messages/search?q={_id(q)}")
    def send(self, inbox_id: str, to: str, subject: str, text: str = "", **extra: Any) -> dict: return self._c.request("POST", f"/v1/inboxes/{_id(inbox_id)}/messages/send", {"to": to, "subject": subject, "text": text, **extra})
    def forward(self, inbox_id: str, message_id: str, to: str, text: str = "") -> dict: return self._c.request("POST", f"/v1/inboxes/{_id(inbox_id)}/messages/{_id(message_id)}/forward", {"to": to, "text": text})
    def reply(self, inbox_id: str, message_id: str, text: str, to: str | None = None) -> dict: return self._c.request("POST", f"/v1/inboxes/{_id(inbox_id)}/messages/{_id(message_id)}/reply", {"text": text, "subject": "Re:", **({"to": to} if to else {})})
    def reply_all(self, inbox_id: str, message_id: str, text: str, to: str | None = None) -> dict: return self._c.request("POST", f"/v1/inboxes/{_id(inbox_id)}/messages/{_id(message_id)}/reply-all", {"text": text, "subject": "Re:", **({"to": to} if to else {})})

    def wait_for_message(
        self,
        inbox_id: str,
        *,
        timeout: int = 30,
        after: str | None = None,
        include_existing: bool = False,
        has_code: bool = False,
        has_link: bool = False,
        has_verification: bool = False,
        from_contains: str | None = None,
        subject_contains: str | None = None,
        direction: str = "received",
    ) -> dict:
        params: dict[str, Any] = {"timeout": int(timeout), "direction": direction}
        for k, v in (("after", after), ("from_contains", from_contains), ("subject_contains", subject_contains)):
            if v:
                params[k] = v
        for k, v in (("include_existing", include_existing), ("has_code", has_code), ("has_link", has_link), ("has_verification", has_verification)):
            if v:
                params[k] = "true"
        return self._c.request("GET", f"/v1/inboxes/{_id(inbox_id)}/messages/wait?{urlencode(params)}", timeout=max(30.0, float(timeout) + 10.0))

    def wait_for_code(self, inbox_id: str, timeout: int = 30, **kwargs: Any) -> str | None:
        res = self.wait_for_message(inbox_id, timeout=timeout, has_code=True, **kwargs)
        codes = (res.get("message") or {}).get("codes") if isinstance(res, dict) else None
        return str(codes[0]) if isinstance(codes, list) and len(codes) == 1 else None

    def wait_for_link(self, inbox_id: str, timeout: int = 30, **kwargs: Any) -> str | None:
        res = self.wait_for_message(inbox_id, timeout=timeout, has_link=True, **kwargs)
        links = (res.get("message") or {}).get("links") if isinstance(res, dict) else None
        return str(links[0]) if links else None

    def wait_for_verification(self, inbox_id: str, timeout: int = 30, **kwargs: Any) -> dict[str, Any]:
        res = self.wait_for_message(inbox_id, timeout=timeout, has_verification=True, **kwargs)
        msg = (res.get("message") or {}) if isinstance(res, dict) else {}
        codes = list(msg.get("codes") or [])
        links = list(msg.get("links") or [])
        return {
            "timed_out": bool(res.get("timed_out")) if isinstance(res, dict) else True,
            "code": str(codes[0]) if isinstance(codes, list) and len(codes) == 1 else None,
            "link": str(links[0]) if links else None,
            "codes": codes,
            "links": links,
            "message": res.get("message") if isinstance(res, dict) else None,
        }


class _Drafts(_Res):
    def create(self, inbox_id: str, to: str | list[str], subject: str = "", text: str = "") -> dict: return self._c.request("POST", "/v1/drafts", {"inbox_id": inbox_id, "to": to, "subject": subject, "text": text})
    def list(self, inbox_id: str | None = None) -> dict: return self._c.request("GET", f"/v1/drafts?inbox_id={_id(inbox_id)}" if inbox_id else "/v1/drafts")
    def get(self, draft_id: str) -> dict: return self._c.request("GET", f"/v1/drafts/{_id(draft_id)}")
    def update(self, draft_id: str, **kwargs: Any) -> dict: return self._c.request("PATCH", f"/v1/drafts/{_id(draft_id)}", kwargs)
    def delete(self, draft_id: str) -> dict: return self._c.request("DELETE", f"/v1/drafts/{_id(draft_id)}")
    def send(self, draft_id: str) -> dict: return self._c.request("POST", f"/v1/drafts/{_id(draft_id)}/send")


class _Threads(_Res):
    def get(self, thread_id: str) -> dict: return self._c.request("GET", f"/v1/threads/{_id(thread_id)}")


class _Pods(_Res):
    def create(self, name: str | None = None, client_id: str | None = None) -> dict: return self._c.request("POST", "/v1/pods", {"name": name, "client_id": client_id})
    def list(self) -> dict: return self._c.request("GET", "/v1/pods")
    def inboxes(self, pod_id: str) -> dict: return self._c.request("GET", f"/v1/pods/{_id(pod_id)}/inboxes")
    def delete(self, pod_id: str) -> dict: return self._c.request("DELETE", f"/v1/pods/{_id(pod_id)}")


class _Domains(_Res):
    def create(self, domain: str) -> dict: return self._c.request("POST", "/v1/domains", {"domain": domain})
    def list(self) -> dict: return self._c.request("GET", "/v1/domains")
    def verify(self, domain_id: str) -> dict: return self._c.request("POST", f"/v1/domains/{_id(domain_id)}/verify")
    def dns_status(self, domain_id: str) -> dict: return self._c.request("GET", f"/v1/domains/{_id(domain_id)}/dns-status")
    def delete(self, domain_id: str) -> dict: return self._c.request("DELETE", f"/v1/domains/{_id(domain_id)}")


class _Lists(_Res):
    def allow(self) -> dict: return self._c.request("GET", "/v1/lists/allow")
    def block(self) -> dict: return self._c.request("GET", "/v1/lists/block")
    def add_allow(self, address: str) -> dict: return self._c.request("POST", "/v1/lists/allow", {"address": address})
    def add_block(self, address: str) -> dict: return self._c.request("POST", "/v1/lists/block", {"address": address})
    def remove_allow(self, entry_id: str) -> dict: return self._c.request("DELETE", f"/v1/lists/allow/{_id(entry_id)}")
    def remove_block(self, entry_id: str) -> dict: return self._c.request("DELETE", f"/v1/lists/block/{_id(entry_id)}")


class _Webhooks(_Res):
    def create(self, url: str, event_types: list[str] | None = None) -> dict: return self._c.request("POST", "/v1/webhooks", {"url": url, "event_types": event_types})
    def list(self) -> dict: return self._c.request("GET", "/v1/webhooks")
    def delete(self, webhook_id: str) -> dict: return self._c.request("DELETE", f"/v1/webhooks/{_id(webhook_id)}")
    def test(self, webhook_id: str) -> dict: return self._c.request("POST", f"/v1/webhooks/{_id(webhook_id)}/test")
    def deliveries(self, webhook_id: str, limit: int = 50) -> dict: return self._c.request("GET", f"/v1/webhooks/{_id(webhook_id)}/deliveries?limit={int(limit)}")
    def replay(self, webhook_id: str, delivery_id: str) -> dict: return self._c.request("POST", f"/v1/webhooks/{_id(webhook_id)}/deliveries/{_id(delivery_id)}/replay")


AgentBox = VoruMail
__all__ = ["VoruMail", "AgentBox"]
