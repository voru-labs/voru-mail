# Voru Mail — AI Agent 编程邮箱 API、SDK 与 MCP Server

[![PyPI voru-mail](https://img.shields.io/pypi/v/voru-mail?label=pypi%20voru-mail)](https://pypi.org/project/voru-mail/)
[![PyPI voru-mail-mcp](https://img.shields.io/pypi/v/voru-mail-mcp?label=pypi%20voru-mail-mcp)](https://pypi.org/project/voru-mail-mcp/)
[![npm voru-mail](https://img.shields.io/npm/v/voru-mail?label=npm%20voru-mail)](https://www.npmjs.com/package/voru-mail)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Website](https://img.shields.io/badge/官网-voru.org-black)](https://voru.org/zh)

[English](README.md) | **简体中文**

**[Voru Mail](https://voru.org/zh)** 官方 Python SDK、TypeScript/JavaScript SDK 与 MCP Server —— 专为 **AI Agent**、**Playwright / Cypress E2E 自动化测试** 和 **自动化工作流** 打造的可编程真实电子邮箱。

- **免手写正则的验证码与链接提取**：一次阻塞调用（`waitForVerification` / `wait_for_verification`）直接返回数字 OTP、字母设备授权码（如 `WDJB-MJHT`）以及包裹在 SendGrid / AWS SES / Postmark 追踪跳转里的登录激活链接。
- **上下文极简与扫描件 PDF OCR**：自动剥离多层历史回复引用输出干净的 `extracted_text`，并对普通及纯图片扫描版 PDF / 图片附件自动运行 RapidOCR 提取 `pdf_text`。
- **托管 Remote MCP + 本地 stdio MCP**：支持 Claude Desktop、Claude Code、Cursor、Windsurf 直连 `https://voru.org/mcp`，也支持通过 `uvx voru-mail-mcp` 本地运行。
- **免注册在线试玩**：提供官网 [10 分钟实时收信沙盒](https://voru.org/zh) 与免费的 [验证码及登录链接在线解析实验室](https://voru.org/otp?lang=zh)。

---

**[n8n 模板与示例事件](examples/n8n/README.zh-CN.md)** · [发票工作流](examples/n8n/01-pdf-invoice-ocr-to-google-sheets.json)

SDK 0.3.2 遇到多个候选码时不自动选取。发票工作流需同时订阅 message.received 和 message.ocr_updated。请在 Errors 分页核对待复核单据。

## 快速开始

前往 **[voru.org](https://voru.org/zh)** 注册免费工作区并生成受控 API 密钥（`ab_...`）。

### 1. 托管 Remote MCP（推荐，零本地安装）

将 Claude Desktop、Claude Code、Cursor、Windsurf 或任意支持 Streamable HTTP 的 MCP 客户端直接连接到 `https://voru.org/mcp`：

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

> 内置 13 个托管工具：`create_inbox`、`list_inboxes`、`delete_inbox`、`wait_for_verification`、`wait_for_message`、`list_messages`、`get_message`、`send_message`、`reply_message`、`search_messages`、`list_threads`、`get_thread` 与 `get_attachment`。

### 2. 本地 stdio MCP（`uvx` / Python）

适用于仅支持本地 stdio 传输的旧版或受限 MCP 客户端：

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

# 阻塞等待数字/字母验证码或激活链接到达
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

## 仓库目录结构

| 路径 | 包 / 用途 | 文档 |
|---|---|---|
| `packages/sdk-python` | Python SDK（`pip install voru-mail`） | [README](packages/sdk-python/README.md) |
| `packages/sdk-ts` | TypeScript / JS SDK（`npm install voru-mail`） | [README](packages/sdk-ts/README.md) |
| `packages/mcp` | 本地 stdio MCP 代理（`uvx voru-mail-mcp`） | [README](packages/mcp/README.md) |
| `examples` | 可直接运行的 Python、Playwright E2E 与 MCP 示例 | [examples/](examples/README.md) |

---

## 完整文档与场景指南

完整的 REST API 手册、Webhook HMAC 验签、自定义域名配置与多租户 Pod 隔离指南均位于 **voru.org**：

- [完整 API 与 SDK 文档](https://voru.org/zh/docs)
- [Playwright & Cypress E2E 邮件验证码自动化测试方案](https://voru.org/zh/use-cases/playwright-email-testing)
- [Claude / Cursor 专属托管 Remote MCP 邮箱服务](https://voru.org/zh/use-cases/mcp-email-server)
- [n8n 邮件 Webhook 与扫描版 PDF 发票 OCR](https://voru.org/zh/use-cases/n8n-pdf-invoice-ocr)
- [SaaS 多租户独立收件箱（Pods）](https://voru.org/zh/use-cases/multi-tenant-agent-inboxes)
- [免费验证码与追踪链接在线提取实验室](https://voru.org/otp?lang=zh)
- [定价与免费额度说明](https://voru.org/zh/pricing)

---

## 开源协议

MIT — 详见 [LICENSE](LICENSE)。
