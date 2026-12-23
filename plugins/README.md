# Plugin packages (Claude Code, ChatGPT/Codex, GitHub Copilot)

Bundled MCP **plugins** for hosts that install from a folder or marketplace.
The MCP **server** is still this repo’s `AUTH_MODE=remote` HTTPS `/mcp` process.
Each package points at `https://mcpgateway.ovaledge.cloud/mcp`.

| Package | Host | Marketplace entry |
|---------|------|-------------------|
| `plugins/claude-ovaledge/` | Claude Code / Cowork | `.claude-plugin/marketplace.json` |
| `plugins/codex-ovaledge/` | ChatGPT + Codex | `.agents/plugins/marketplace.json` |
| `plugins/copilot-ovaledge/` | GitHub Copilot (CLI + VS Code) | `.github/plugin/marketplace.json` |
| `plugins/copilot-m365/` | Microsoft 365 Copilot (`atk install`) | `appPackage/manifest.json` |

How to connect:
[docs/client-setup/SETUP_CLAUDE.md](../docs/client-setup/SETUP_CLAUDE.md),
[docs/client-setup/SETUP_CODEX.md](../docs/client-setup/SETUP_CODEX.md),
[docs/client-setup/SETUP_VSCODE_GITHUB_COPILOT.md](../docs/client-setup/SETUP_VSCODE_GITHUB_COPILOT.md).

Do not put secrets, Okta client secrets, or live challenge tokens in these files.
Copilot and Codex use Agent Plugins 1.0 (`plugin.json` + root `mcp.json` + `skills/`).
Claude uses `.claude-plugin/plugin.json` and `.mcp.json`. `plugins/copilot-m365/`
is the Microsoft 365 app package (`manifest.json`) built from the same gateway
and skill. Package it with `atk package`, then `atk install --scope Personal`.
VS Code workspace MCP (`.vscode/mcp.json`, top-level `servers`) is a separate
config from these plugins.
