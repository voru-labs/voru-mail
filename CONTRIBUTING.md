# Contributing to Voru Mail SDKs & MCP

Thank you for helping improve the Voru Mail developer tools!

## Reporting Issues

- **Email parser edge cases** (missing OTP codes, device codes, or wrapped magic links): test the HTML/text payload at [https://voru.org/otp](https://voru.org/otp) first and include a redacted sample in a [GitHub Issue](https://github.com/voru-labs/voru-mail/issues).
- **SDK or MCP bugs**: include your package version (`voru-mail` / `voru-mail-mcp`), runtime (Python/Node version or MCP client), and minimal reproduction steps in [Issues](https://github.com/voru-labs/voru-mail/issues).
- **Security issues**: please do not open public issues for vulnerabilities or leaked credentials. Contact support via your workspace at [https://voru.org/en](https://voru.org/en).

## Pull Requests

1. Keep changes scoped to `packages/sdk-python`, `packages/sdk-ts`, `packages/mcp`, or `examples/`.
2. Maintain zero-dependency runtime simplicity (`httpx` only in Python; native `fetch` in Node/TS).
3. Update the relevant README or example if you add or adjust public parameters.
