# Voru Mail n8n 工作流模板

[English](README.md) | **简体中文**

开箱即用的 **[n8n](https://n8n.io)** 自动化工作流模板，由 **[Voru Mail](https://voru.org/zh?ref=github)** 驱动 —— 专为 AI Agent 与自动化流水线打造的可编程真实邮箱，原生提供 HMAC 签名 Webhook、内置扫描版 PDF / 图片附件 RapidOCR（`pdf_text`）、历史引用清洗（`extracted_text`）、验证码与登录链接提取，以及保持原会话线程的回复接口。

> **为什么在 n8n 中搭配 Voru Mail？** 告别繁琐的 Google Cloud Gmail OAuth 审核、7 天令牌过期、脆弱的 IMAP 轮询以及额外按页计费的外部 OCR API。为每条业务流分配专属真实邮箱（`*@agent.voru.org` 或你自己的自定义域名），每封来信通过 `message.received` Webhook 直接推送结构化 JSON。
> 查看完整方案介绍：**[n8n 免配 Gmail OAuth 扫描版 PDF 发票 OCR](https://voru.org/zh/use-cases/n8n-pdf-invoice-ocr?ref=github)**。

---

## 包含的工作流模板

| 编号 | 工作流 JSON | 场景 | 核心能力 | 所需凭据 |
|---|---|---|---|---|
| 01 | [`01-pdf-invoice-ocr-to-google-sheets.json`](01-pdf-invoice-ocr-to-google-sheets.json) | **PDF 发票 OCR → Google Sheets** | 重复事件去重（`$getWorkflowStaticData` + 表格 `dedupe_key` 幂等 Upsert）、缺失 OCR 时自动回查 Voru API（`GET /messages/{id}`）、OpenAI 结构化提取 + 正则降级兜底、异常/非 PDF 写入 `Errors` 分页、自动打标 `invoice-processed` | Voru Mail API Key、OpenAI API Key、Google Sheets OAuth2 |
| 02 | [`02-ai-email-support-assistant.json`](02-ai-email-support-assistant.json) | **AI 邮件客服助手（人工审批 Human-in-the-Loop）** | 直接读取清洗后正文 `extracted_text`、防自回信/`noreply@` 循环保护、AI 分类/紧急度/摘要/草稿生成、通过 Slack 或 Telegram 发送带签名 Token 的一键批准/驳回链接（n8n `Wait` 节点，24 小时有效）、审批通过后调用 `POST .../reply` 原线程回复 | Voru Mail API Key、OpenAI API Key、Slack API（或 Telegram Bot API） |
| 03 | [`03-email-to-telegram-slack-notification.json`](03-email-to-telegram-slack-notification.json) | **邮件实时告警 → Telegram & Slack（关键词路由）** | 按关键词自动分级路由（`urgent` → P1、`billing` → P2、`support` → P2、`general` → P3）、附带预计算 `summary`、自动高亮验证码 `codes[]` 与附件数量、支持 Telegram / Slack 独立开关 | Telegram Bot API 和/或 Slack API |

---

## 工作流架构预览

### 01 · PDF 发票 OCR 自动写入 Google Sheets

**升级提示**　重新导入模板 01，同时订阅 message.received 和 message.ocr_updated。后台识别完成后由第二种事件继续处理。每份附件单独解析，单个附件中混有多张发票需人工复核。仅当模型置信度高且发票号、开票方、币种和总额均能与原文核对时才自动写表。模型不可用时正则只做预提取，异常写到 Errors。任一附件需复核时整封暂停入账。按组织、开票方和发票号生成新的 dedupe_key，使用已有表格前请先核对历史键，避免重复入账。

![PDF 发票 OCR 写入 Google Sheets](diagrams/01-pdf-invoice-ocr-to-google-sheets.svg)

```mermaid
flowchart LR
    W["Voru Mail Webhook (message.received)"] --> C["Workflow Config"]
    C --> V["校验、去重并检查发票附件"]
    V --> H{"含 PDF 或 pdf_text?"}
    H -->|是| F{"需要回查 OCR?"}
    F -->|是| API["GET /v1/inboxes/{id}/messages/{mid}"]
    API --> M["合并 OCR 文本"] --> P["构建提取 Prompt"]
    F -->|否| P
    P --> LLM["OpenAI JSON 字段提取"] --> PV["解析校验 (+ 正则降级)"]
    PV --> OK{"字段有效?"}
    OK -->|是| GS["Upsert 写入 Google Sheets"] --> L["PATCH 打标 invoice-processed"]
    OK -->|否| ERR["格式化错误日志"] --> EGS["写入 Errors 分页"]
    H -->|否| D{"重复事件或测试 Ping?"}
    D -->|是| SKIP["静默跳过"]
    D -->|否| ERR
```

### 02 · AI 邮件客服助手（人工确认后原线程回复）

![AI 邮件客服助手](diagrams/02-ai-email-support-assistant.svg)

```mermaid
flowchart LR
    W["Voru Mail Webhook (message.received)"] --> C["Workflow Config"]
    C --> N["标准化、去重并过滤 noreply"]
    N --> G{"进入处理?"}
    G -->|否| SKIP["跳过忽略或重复邮件"]
    G -->|是| P["构建分诊 Prompt"] --> LLM["OpenAI 分类、摘要与回复草稿"]
    LLM --> A["生成签名审批链接"] --> CH{"审批通道?"}
    CH -->|Telegram| TG["发送 Telegram 审批卡片"] --> WAIT["等待人工审批 (24h)"]
    CH -->|Slack| SL["发送 Slack 审批卡片"] --> WAIT
    WAIT --> VER["校验审批 Token 与结论"] --> AP{"人工批准?"}
    AP -->|是| REP["POST /v1/inboxes/{id}/messages/{mid}/reply"]
    AP -->|否| REJ["草稿已驳回或超时"]
```

### 03 · 邮件关键词分级通知（Telegram & Slack）

![邮件告警推送至 Telegram 与 Slack](diagrams/03-email-to-telegram-slack-notification.svg)

```mermaid
flowchart LR
    W["Voru Mail Webhook (message.received)"] --> C["Workflow Config"]
    C --> R["解析、去重与关键词分级 (Urgent/Billing/Support/General)"]
    R --> G{"发送通知?"}
    G -->|否| SKIP["跳过重复或测试 Ping"]
    G -->|是| T{"开启 Telegram?"}
    G -->|是| S{"开启 Slack?"}
    T -->|是| TG["发送 Telegram 通知"]
    S -->|是| SL["发送 Slack 通知"]
```

---

## 快速上手步骤

### 1. 导入模板到 n8n

1. 打开你的 n8n 工作区（n8n Cloud 或自托管 `v1.x+`）。
2. 点击 **Workflows → Add workflow → 右上角 ⋮ → Import from File…**
3. 选择本目录中的任意 `.json` 文件（例如 `01-pdf-invoice-ocr-to-google-sheets.json`）。
4. 画布左上角的彩色 **Setup Guide** 便签提供了简明字段指引。

### 2. 配置凭据（零硬编码密钥）

所有工作流 JSON 均**不包含任何硬编码密钥、Token 或群组 ID**。请在 **n8n → Credentials** 中新建对应凭据并绑定到节点：

| 模板中的凭据名 | n8n 凭据类型 | 填写说明 |
|---|---|---|
| `Voru Mail API Key` | **Header Auth** (`httpHeaderAuth`) | Name: `X-API-Key` · Value: `ab_live_...`（前往 [voru.org](https://voru.org/zh?ref=github) 控制台生成） |
| `OpenAI API Key` | **Header Auth** (`httpHeaderAuth`) | Name: `Authorization` · Value: `Bearer sk-...`（也支持通过 `OPENAI_BASE_URL` 对接任意兼容 OpenAI 的模型网关） |
| `Google Sheets account` | **Google Sheets OAuth2 API** | n8n 标准 Google OAuth 授权（模板 01） |
| `Slack API` | **Slack API**（Bot Token） | 需具备 `chat:write` 权限并邀请机器人进入目标频道（模板 02、03） |
| `Telegram Bot API` | **Telegram API** | 通过 `@BotFather` 获取的 Bot Token（模板 02、03） |

> **通过 `Workflow Config` 或环境变量配置**：每个模板紧跟 Webhook 触发器后都提供了统一的 `Workflow Config` 节点，你可以直接在节点内填写表 ID / 频道 ID / 关键词，或通过 n8n 环境变量（`$env.*`）统一注入。

### 3. 准备 Google Sheets 表头（仅模板 01）

在目标表格中创建两个工作表，并在第 1 行填入以下列名：

- **分页 `Invoices`**：
  `dedupe_key` | `invoice_date` | `due_date` | `vendor` | `invoice_number` | `amount` | `currency` | `sender` | `subject` | `attachments` | `confidence` | `extraction_source` | `processed_at`
- **分页 `Errors`**：
  `logged_at` | `event_id` | `inbox_id` | `message_id` | `sender` | `subject` | `attachments` | `error_reason`

### 4. 在 Voru Mail 绑定 Webhook

1. 激活导入的 n8n 工作流，复制 `Voru Mail Webhook` 节点的 **Production URL**（如 `https://your-n8n.example/webhook/voru-mail/invoice-ocr`）。
2. 在 **[Voru Mail 控制台](https://voru.org/zh?ref=github)** 创建专属收件箱（如 `invoices@agent.voru.org`、`support@agent.voru.org` 或已验证的自定义域名邮箱）。
3. 在控制台 **Webhooks** 页面或通过 REST API 订阅 `message.received`：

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

4. 在 Voru Mail 控制台点击 **Test**（或调用 `POST /v1/webhooks/{webhook_id}/test`）。三个模板都会正常返回 HTTP `200` 并静默跳过 `webhook.test` 探活事件，不会产生垃圾通知或误报错误。

#### 可选：开启 HMAC-SHA256 验签（`X-AgentBox-Signature`）

Voru Mail 每次推送 Webhook 时都会使用该 Webhook 的 `secret` 对原始请求体计算 HMAC-SHA256，并在请求头附带：
- `X-AgentBox-Event`: `message.received`（或 `webhook.test`）
- `X-AgentBox-Signature`: 小写十六进制 HMAC-SHA256 签名

三个模板的代码节点均内置了可选验签逻辑。在自托管 n8n 中如需强制开启：
1. 设置环境变量 `VORU_WEBHOOK_SECRET=<你的 Webhook Secret>`。
2. 允许内置 crypto 模块：`NODE_FUNCTION_ALLOW_BUILTIN=crypto`。

---

## 本地调试（脱敏示例载荷）

使用 [`sample-payloads/`](sample-payloads/) 中的脱敏 JSON 样例，可以直接向 n8n 的 **Test URL**（`/webhook-test/...`）发送请求验证整条链路：

```bash
# 模板 01 — 扫描版 PDF 发票来信（提取字段并 Upsert 写入 Google Sheets）
curl -X POST http://localhost:5678/webhook-test/voru-mail/invoice-ocr \
  -H "Content-Type: application/json" \
  -H "X-AgentBox-Event: message.received" \
  -d @sample-payloads/01-pdf-invoice.json

# 模板 01 — 重复发送同一载荷验证去重拦截
curl -X POST http://localhost:5678/webhook-test/voru-mail/invoice-ocr \
  -H "Content-Type: application/json" \
  -H "X-AgentBox-Event: message.received" \
  -d @sample-payloads/01-pdf-invoice.json

# 模板 01 — 无 PDF 附件来信（走 Errors 错误记录分支）
curl -X POST http://localhost:5678/webhook-test/voru-mail/invoice-ocr \
  -H "Content-Type: application/json" \
  -H "X-AgentBox-Event: message.received" \
  -d @sample-payloads/01-non-pdf-email.json

# 模板 02 — 客户邮件（已自动剥离历史引用）
curl -X POST http://localhost:5678/webhook-test/voru-mail/support-assistant \
  -H "Content-Type: application/json" \
  -H "X-AgentBox-Event: message.received" \
  -d @sample-payloads/02-support-inquiry.json

# 模板 03 — P1 紧急告警（含验证码与验证链接）
curl -X POST http://localhost:5678/webhook-test/voru-mail/email-alerts \
  -H "Content-Type: application/json" \
  -H "X-AgentBox-Event: message.received" \
  -d @sample-payloads/03-urgent-billing-alert.json
```

---

## 相关链接

- **[Voru Mail 官网与 10 分钟免注册实时沙盒](https://voru.org/zh?ref=github)**
- **[完整 REST API 与 Webhook 开发文档](https://voru.org/zh/docs?ref=github)**
- **[n8n PDF 发票 OCR 场景方案](https://voru.org/zh/use-cases/n8n-pdf-invoice-ocr?ref=github)**
- **[n8n 社区模板提交英文文案](n8n-community-submission.md)**
