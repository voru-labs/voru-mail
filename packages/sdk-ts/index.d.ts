export interface InboxCreateInput { username?: string; domain?: string; display_name?: string; client_id?: string; metadata?: Record<string, unknown>; pod_id?: string; }
export interface InboxUpdateInput { display_name?: string; metadata?: Record<string, unknown>; }
export interface Inbox { inbox_id: string; organization_id: string; pod_id: string; username: string; domain: string; display_name: string; client_id: string | null; metadata: Record<string, unknown>; created_at: string; }
export interface InboxCredentials { inbox_id: string; imap_host: string; imap_port: number; smtp_host: string; smtp_port: number; username: string; password: string; }
export interface AttachmentInput { filename: string; content_type?: string; content: string; }
export interface AttachmentSummary { attachment_id: string; filename: string; content_type: string; size: number; ocr_text?: string; ocr_status?: string; }
export interface AttachmentDownload extends AttachmentSummary { content: string; }
export interface Message {
  message_id: string; inbox_id: string; thread_id: string; organization_id: string; from_: string; direction: "sent" | "received";
  to: string[]; cc: string[]; bcc: string[]; subject: string; text: string; html: string; extracted_text: string;
  codes: string[]; code_ambiguous?: boolean; links: string[]; summary: string; pdf_text: string; labels: string[];
  in_reply_to: string | null; reply_to: string | null; created_at: string; attachments: AttachmentSummary[];
}
export interface SendMessageInput { to?: string | string[]; subject?: string; text?: string; html?: string; cc?: string[]; bcc?: string[]; reply_to?: string; labels?: string[]; attachments?: AttachmentInput[]; }
export interface WaitMessageOptions { timeout?: number; after?: string; includeExisting?: boolean; hasCode?: boolean; hasLink?: boolean; hasVerification?: boolean; fromContains?: string; subjectContains?: string; direction?: "received" | "sent" | "any"; }
export interface WaitMessageResponse { timed_out: boolean; message: Message | null; }
export interface WaitVerificationResponse { timed_out: boolean; code: string | null; link: string | null; codes: string[]; links: string[]; message: Message | null; }
export interface ThreadSummary { thread_id: string; inbox_id: string; subject: string; created_at: string; updated_at: string; }
export interface ThreadDetail extends ThreadSummary { messages: Message[]; }
export interface Draft { draft_id: string; inbox_id: string; to: string[]; subject: string; text: string; created_at: string; }
export interface DraftCreateInput { inbox_id: string; to: string | string[]; subject?: string; text?: string; }
export interface DraftUpdateInput { to?: string | string[]; subject?: string; text?: string; }
export interface Pod { pod_id: string; name: string; client_id: string | null; created_at: string; }
export interface PodCreateInput { name?: string; client_id?: string; }
export interface DnsRecord { type: string; name: string; value: string; }
export interface DnsRecordStatus extends DnsRecord { ok: boolean; found: string[]; }
export interface Domain { domain_id: string; domain: string; verified: boolean; pod_id: string | null; dns: DnsRecord[]; }
export interface DomainDnsStatusResponse { domain_id: string; domain: string; verified: boolean; records: DnsRecordStatus[]; }
export interface ListEntry { id: string; address: string; }
export interface Webhook { webhook_id: string; url: string; secret?: string; secret_prefix?: string; event_types: string[]; inbox_ids: string[]; pod_ids: string[]; }
export interface WebhookCreateInput { url: string; event_types?: string[]; inbox_ids?: string[]; pod_ids?: string[]; }
export interface WebhookDelivery { id: string; webhook_id: string; event_type: string; event_id: string; payload: string; status_code: number; ok: boolean; duration_ms: number; response_body: string; error: string; attempt: number; created_at: string; }

type Ok = { ok: boolean };

export class VoruMail {
  constructor(apiKey: string, baseUrl?: string);
  apiKey: string;
  baseUrl: string;
  request<T = unknown>(method: string, path: string, json?: unknown): Promise<T>;
  inboxes: {
    create(body?: InboxCreateInput): Promise<Inbox>;
    list(podId?: string): Promise<{ count: number; inboxes: Inbox[] }>;
    get(id: string): Promise<Inbox>;
    update(inboxId: string, body: InboxUpdateInput): Promise<Inbox>;
    delete(inboxId: string): Promise<Ok>;
    send(inboxId: string, msg: SendMessageInput): Promise<Message>;
    messages(inboxId: string, limit?: number): Promise<{ messages: Message[] }>;
    getMessage(inboxId: string, messageId: string): Promise<Message>;
    waitForMessage(inboxId: string, opts?: WaitMessageOptions): Promise<WaitMessageResponse>;
    waitForCode(inboxId: string, opts?: Omit<WaitMessageOptions, "hasCode">): Promise<string | null>;
    waitForLink(inboxId: string, opts?: Omit<WaitMessageOptions, "hasLink">): Promise<string | null>;
    waitForVerification(inboxId: string, opts?: Omit<WaitMessageOptions, "hasVerification">): Promise<WaitVerificationResponse>;
    getAttachment(inboxId: string, messageId: string, attachmentId: string): Promise<AttachmentDownload>;
    search(inboxId: string, q: string): Promise<{ query: string; messages: Message[] }>;
    reply(inboxId: string, messageId: string, body: SendMessageInput): Promise<Message>;
    replyAll(inboxId: string, messageId: string, body: SendMessageInput): Promise<Message>;
    forward(inboxId: string, messageId: string, body: SendMessageInput): Promise<Message>;
    threads(inboxId: string): Promise<{ threads: ThreadSummary[] }>;
    credentials(inboxId: string): Promise<InboxCredentials>;
  };
  threads: { get(threadId: string): Promise<ThreadDetail> };
  drafts: {
    create(body: DraftCreateInput): Promise<Draft>;
    list(inboxId?: string): Promise<{ drafts: Draft[] }>;
    get(draftId: string): Promise<Draft>;
    update(draftId: string, body: DraftUpdateInput): Promise<Draft>;
    delete(draftId: string): Promise<Ok>;
    send(draftId: string): Promise<Message>;
  };
  pods: {
    create(body?: PodCreateInput): Promise<Pod>;
    list(): Promise<{ pods: Pod[] }>;
    inboxes(podId: string): Promise<{ count: number; inboxes: Inbox[] }>;
    delete(podId: string): Promise<Ok>;
  };
  domains: {
    create(body: { domain: string; pod_id?: string }): Promise<Domain>;
    list(): Promise<{ domains: Domain[] }>;
    verify(domainId: string): Promise<{ verified: boolean; domain: string; dns: DnsRecord[] }>;
    dnsStatus(domainId: string): Promise<DomainDnsStatusResponse>;
    delete(domainId: string): Promise<Ok>;
  };
  lists: {
    allow(): Promise<{ entries: ListEntry[] }>;
    block(): Promise<{ entries: ListEntry[] }>;
    addAllow(address: string): Promise<ListEntry>;
    addBlock(address: string): Promise<ListEntry>;
    removeAllow(entryId: string): Promise<Ok>;
    removeBlock(entryId: string): Promise<Ok>;
  };
  webhooks: {
    create(body: WebhookCreateInput): Promise<Webhook>;
    list(): Promise<{ webhooks: Webhook[] }>;
    delete(webhookId: string): Promise<Ok>;
    test(webhookId: string): Promise<{ ok: boolean; status_code: number; duration_ms?: number; error?: string }>;
    deliveries(webhookId: string, limit?: number): Promise<{ deliveries: WebhookDelivery[] }>;
    replay(webhookId: string, deliveryId: string): Promise<{ ok: boolean; status_code: number; duration_ms: number; error: string; delivery: WebhookDelivery | null }>;
  };
}

export { VoruMail as AgentBox };
