export class VoruMail {
  constructor(apiKey, baseUrl = "https://voru.org") {
    this.apiKey = apiKey;
    this.baseUrl = baseUrl.replace(/\/$/, "");
    const id = (v) => encodeURIComponent(v);
    const req = (m, p, b) => this.request(m, p, b);
    this.inboxes = {
      create: (b = {}) => req("POST", "/v1/inboxes", b),
      list: (podId) => req("GET", podId ? `/v1/inboxes?pod_id=${id(podId)}` : "/v1/inboxes"),
      get: (i) => req("GET", `/v1/inboxes/${id(i)}`),
      update: (i, b) => req("PATCH", `/v1/inboxes/${id(i)}`, b),
      delete: (i) => req("DELETE", `/v1/inboxes/${id(i)}`),
      send: (i, b) => req("POST", `/v1/inboxes/${id(i)}/messages/send`, b),
      messages: (i, limit = 20) => req("GET", `/v1/inboxes/${id(i)}/messages?limit=${Number(limit) || 20}`),
      getMessage: (i, m) => req("GET", `/v1/inboxes/${id(i)}/messages/${id(m)}`),
      waitForMessage: (i, o = {}) => {
        const p = new URLSearchParams();
        for (const [k, v] of [["timeout", o.timeout], ["after", o.after], ["from_contains", o.fromContains], ["subject_contains", o.subjectContains], ["direction", o.direction]]) {
          if (v !== undefined && v !== "") p.set(k, String(v));
        }
        for (const [k, v] of [["include_existing", o.includeExisting], ["has_code", o.hasCode], ["has_link", o.hasLink], ["has_verification", o.hasVerification]]) {
          if (v) p.set(k, "true");
        }
        const qs = p.toString();
        return req("GET", `/v1/inboxes/${id(i)}/messages/wait${qs ? `?${qs}` : ""}`);
      },
      waitForCode: async (i, o = {}) => {
        const codes = (await this.inboxes.waitForMessage(i, { ...o, hasCode: true }))?.message?.codes;
        return Array.isArray(codes) && codes.length === 1 ? codes[0] : null;
      },
      waitForLink: async (i, o = {}) => (await this.inboxes.waitForMessage(i, { ...o, hasLink: true }))?.message?.links?.[0] ?? null,
      waitForVerification: async (i, o = {}) => {
        const res = await this.inboxes.waitForMessage(i, { ...o, hasVerification: true });
        const msg = res?.message ?? null;
        const codes = Array.isArray(msg?.codes) ? msg.codes : [];
        const links = Array.isArray(msg?.links) ? msg.links : [];
        return {
          timed_out: Boolean(res?.timed_out),
          code: codes.length === 1 ? codes[0] : null,
          link: links[0] ?? null,
          codes,
          links,
          message: msg,
        };
      },
      getAttachment: (i, m, a) => req("GET", `/v1/inboxes/${id(i)}/messages/${id(m)}/attachments/${id(a)}`),
      search: (i, q) => req("GET", `/v1/inboxes/${id(i)}/messages/search?q=${id(q)}`),
      reply: (i, m, b) => req("POST", `/v1/inboxes/${id(i)}/messages/${id(m)}/reply`, b),
      replyAll: (i, m, b) => req("POST", `/v1/inboxes/${id(i)}/messages/${id(m)}/reply-all`, b),
      forward: (i, m, b) => req("POST", `/v1/inboxes/${id(i)}/messages/${id(m)}/forward`, b),
      threads: (i) => req("GET", `/v1/inboxes/${id(i)}/threads`),
      credentials: (i) => req("GET", `/v1/inboxes/${id(i)}/credentials`),
    };
    this.threads = { get: (t) => req("GET", `/v1/threads/${id(t)}`) };
    this.drafts = {
      create: (b) => req("POST", "/v1/drafts", b),
      list: (i) => req("GET", i ? `/v1/drafts?inbox_id=${id(i)}` : "/v1/drafts"),
      get: (d) => req("GET", `/v1/drafts/${id(d)}`),
      update: (d, b) => req("PATCH", `/v1/drafts/${id(d)}`, b),
      delete: (d) => req("DELETE", `/v1/drafts/${id(d)}`),
      send: (d) => req("POST", `/v1/drafts/${id(d)}/send`),
    };
    this.pods = {
      create: (b = {}) => req("POST", "/v1/pods", b),
      list: () => req("GET", "/v1/pods"),
      inboxes: (p) => req("GET", `/v1/pods/${id(p)}/inboxes`),
      delete: (p) => req("DELETE", `/v1/pods/${id(p)}`),
    };
    this.domains = {
      create: (b) => req("POST", "/v1/domains", b),
      list: () => req("GET", "/v1/domains"),
      verify: (d) => req("POST", `/v1/domains/${id(d)}/verify`),
      dnsStatus: (d) => req("GET", `/v1/domains/${id(d)}/dns-status`),
      delete: (d) => req("DELETE", `/v1/domains/${id(d)}`),
    };
    this.lists = {
      allow: () => req("GET", "/v1/lists/allow"),
      block: () => req("GET", "/v1/lists/block"),
      addAllow: (address) => req("POST", "/v1/lists/allow", { address }),
      addBlock: (address) => req("POST", "/v1/lists/block", { address }),
      removeAllow: (e) => req("DELETE", `/v1/lists/allow/${id(e)}`),
      removeBlock: (e) => req("DELETE", `/v1/lists/block/${id(e)}`),
    };
    this.webhooks = {
      create: (b) => req("POST", "/v1/webhooks", b),
      list: () => req("GET", "/v1/webhooks"),
      delete: (w) => req("DELETE", `/v1/webhooks/${id(w)}`),
      test: (w) => req("POST", `/v1/webhooks/${id(w)}/test`),
      deliveries: (w, limit = 50) => req("GET", `/v1/webhooks/${id(w)}/deliveries?limit=${Number(limit) || 50}`),
      replay: (w, d) => req("POST", `/v1/webhooks/${id(w)}/deliveries/${id(d)}/replay`),
    };
  }

  async request(method, path, json) {
    const res = await fetch(`${this.baseUrl}${path}`, {
      method,
      headers: { "X-API-Key": this.apiKey, "Content-Type": "application/json" },
      body: json ? JSON.stringify(json) : undefined,
    });
    if (!res.ok) throw new Error(`${res.status}: ${await res.text()}`);
    const text = await res.text();
    return text ? JSON.parse(text) : null;
  }
}

export const AgentBox = VoruMail;
