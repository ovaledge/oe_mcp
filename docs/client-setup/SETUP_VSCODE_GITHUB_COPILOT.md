# VS Code + GitHub Copilot + OvalEdge MCP

**Last reviewed:** December 2026.

This guide is for **GitHub Copilot** in **Visual Studio Code** only. For **Microsoft Copilot** (Copilot Studio / Teams / M365 agents), use [SETUP_MICROSOFT_COPILOT.md](SETUP_MICROSOFT_COPILOT.md) — do not use this file.

[Add and manage MCP servers in VS Code](https://code.visualstudio.com/docs/copilot/customization/mcp-servers) · [MCP configuration reference](https://code.visualstudio.com/docs/copilot/reference/mcp-configuration)

VS Code does **not** use Cursor’s `mcpServers` shape. GitHub Copilot reads **`mcp.json`** with a top-level **`servers`** object, and HTTP servers use **`"type": "http"`**.

**Where to put `mcp.json`**

- **Workspace:** `.vscode/mcp.json` in the project
- **User-wide:** Command Palette → **MCP: Open User Configuration**
- **Guided:** Command Palette → **MCP: Add Server**

Use **`MCP_HTTP_STATELESS=false`** on the server when the client needs **GET `/mcp`** (Streamable HTTP vs SSE fallback — same guidance as Cursor / Claude Code).

On **HTTPS** MCP URLs, **`X-Forwarded-Proto`** is usually unnecessary; keep it if middleware returns **`tls_required`**.

The **GitHub CLI** does not configure VS Code MCP servers for your Lambda URL—you configure **`mcp.json`** in VS Code.

---

## Remote HTTP (`remote_credentials`)

Replace **`YOUR_PUBLIC_MCP_BASE_URL`** with the host from deploy output **`MCPEndpointUrl`** (keep **`https://`** and **`/mcp`**). This is **not** OvalEdge **`OVALEDGE_BASE_URL`**.

Prefer **`inputs`** for secrets — see VS Code *Input variables for sensitive data* in the MCP configuration reference.

### Two headers (recommended for VS Code)

VS Code supports multiple custom headers on HTTP MCP servers:

```json
{
  "inputs": [
    {
      "type": "promptString",
      "id": "ovaledge-token",
      "description": "OvalEdge user token",
      "password": true
    },
    {
      "type": "promptString",
      "id": "ovaledge-secret",
      "description": "OvalEdge user secret",
      "password": true
    }
  ],
  "servers": {
    "ovaledge-remote": {
      "type": "http",
      "url": "https://YOUR_PUBLIC_MCP_BASE_URL/mcp",
      "headers": {
        "X-OvalEdge-Token": "${input:ovaledge-token}",
        "X-OvalEdge-Secret": "${input:ovaledge-secret}"
      }
    }
  }
}
```

### Single combined header (optional)

If you prefer one secret prompt, use **`X-OvalEdge-Credentials`** with value **`token::secret`** (no spaces around `::`):

```json
{
  "inputs": [
    {
      "type": "promptString",
      "id": "ovaledge-credentials",
      "description": "OvalEdge credentials as token::secret",
      "password": true
    }
  ],
  "servers": {
    "ovaledge-remote": {
      "type": "http",
      "url": "https://YOUR_PUBLIC_MCP_BASE_URL/mcp",
      "headers": {
        "X-OvalEdge-Credentials": "${input:ovaledge-credentials}"
      }
    }
  }
}
```

---

## Local stdio (optional)

GitHub Copilot MCP is **HTTP-first**. For local **`AUTH_MODE=local`**, use the same Poetry **`oe-mcp-local`** pattern as [SETUP_CURSOR.md](SETUP_CURSOR.md#local-stdio-configuration) inside **`mcp.json`** with `"type": "stdio"` if your VS Code build supports command-based servers:

```json
{
  "servers": {
    "ovaledge-local": {
      "type": "stdio",
      "command": "poetry",
      "args": [
        "-C",
        "/absolute/path/to/oe_mcp",
        "run",
        "oe-mcp-local"
      ],
      "env": {
        "OVALEDGE_BASE_URL": "https://YOUR_OVALEDGE_APP_BASE_URL",
        "OVALEDGE_USER_TOKEN": "your-user-token",
        "OVALEDGE_USER_SECRET": "your-user-secret",
        "OVALEDGE_HTTP_AUTH_SCHEME": "jwt",
        "AUTH_MODE": "local"
      }
    }
  }
}
```

---

## Remote OAuth (`AUTH_MODE=remote`)

Use when the MCP server is deployed with **Okta Connect** (browser login; no `X-OvalEdge-*` headers). Server setup: [README_REMOTE_MCP.md](../../README_REMOTE_MCP.md#auth_moderremote-okta--oidc-connect). Lambda ZIP: [infra/DEPLOY.md — Okta Connect Lambda ZIP](../../infra/DEPLOY.md#okta-connect-lambda-zip).

### Okta Sign-in redirect URIs (required)

VS Code / GitHub Copilot use a **loopback** callback. Okta requires an **exact** port match — do **not** rely on a random ephemeral port.

Register:

```text
http://localhost:8790/callback
http://127.0.0.1:8790/callback
```

Full allowlist (Cursor, Claude, Microsoft Copilot): [README_REMOTE_MCP.md — Okta redirect URIs (all clients)](../../README_REMOTE_MCP.md#okta-redirect-uris-all-clients).

### `.vscode/mcp.json` (or user MCP config)

```json
{
  "servers": {
    "ovaledge-remote-oauth": {
      "type": "http",
      "url": "https://YOUR_PUBLIC_MCP_BASE_URL/mcp",
      "oauth": {
        "callbackPort": 8790
      }
    }
  }
}
```

- **`callbackPort: 8790`** must match the Okta redirect URIs above.
- **Do not** put `OAUTH_CLIENT_SECRET` in this file. Keep secrets on the Lambda/server; `POST /register` supplies the confidential client when needed.
- If your VS Code build requires `oauth.clientId`, set it to the same value as server `OAUTH_CLIENT_ID` (public id only).

Complete the browser Connect flow when VS Code prompts. If Okta rejects `redirect_uri`, confirm port **8790** is on the app allowlist.

**GitHub Copilot CLI** (when supported): use the same fixed callback port via the CLI’s OAuth / `callbackPort` option so it matches Okta.

---

## In-repo plugin package

For **GitHub Copilot CLI** and **VS Code agent plugins**, this repo ships
[`plugins/copilot-ovaledge/`](../../plugins/copilot-ovaledge/). It is Agent
Plugins 1.0 (same shape as the Codex package): root `plugin.json`, root
`mcp.json`, and `skills/ovaledge-mcp-workflows/`. The MCP **server** is still
`https://mcpgateway.ovaledge.cloud/mcp`.

This is **not** `.vscode/mcp.json`. Workspace MCP uses a top-level `servers`
object (sections above). The plugin uses Agent Plugins `mcpServers` and
`"type": "streamable-http"`.

| File | Role |
|------|------|
| `plugins/copilot-ovaledge/plugin.json` | Agent Plugins 1.0 manifest |
| `plugins/copilot-ovaledge/mcp.json` | Streamable HTTP URL for the OvalEdge gateway |
| `plugins/copilot-ovaledge/skills/ovaledge-mcp-workflows/` | Routing skill; playbooks stay on `docs://ovaledge/mcp_workflows` |

The catalog is [`.github/plugin/marketplace.json`](../../.github/plugin/marketplace.json).

From the **oe_mcp** repo root:

```bash
copilot plugin marketplace add ./
copilot plugin install ovaledge@ovaledge-mcp
```

In a Copilot CLI session, `/plugin marketplace add ./` then install **ovaledge**.
In VS Code, add this repo as a plugin marketplace (`chat.plugins.marketplaces`)
or point `chat.pluginLocations` at `plugins/copilot-ovaledge` while developing.

Complete OAuth when prompted, then start a **new** session before using tools
or the bundled skill. Register Okta loopback URIs on port **8790** (see
[Remote OAuth](#remote-oauth-auth_moderremote)). Do not put Okta secrets in
the plugin.

---

## Troubleshooting

| Symptom | Action |
| ------- | ------ |
| Server not listed | Command Palette → **MCP: List Servers** / reload window |
| Auth headers ignored | Confirm `"type": "http"` and `headers` under `servers` (not Cursor `mcpServers`) |
| OAuth redirect mismatch | Register **8790** in Okta; set `"oauth": { "callbackPort": 8790 }` |
| Confused with Microsoft Copilot | Use [SETUP_MICROSOFT_COPILOT.md](SETUP_MICROSOFT_COPILOT.md) instead |

---

## References

- [README_REMOTE_MCP.md](../../README_REMOTE_MCP.md) — auth, deploy, testing
- [README_LOCAL_MCP.md](../../README_LOCAL_MCP.md) — local stdio mode
- [SETUP_MICROSOFT_COPILOT.md](SETUP_MICROSOFT_COPILOT.md) — Microsoft Copilot Studio (not this guide)
- [docs/client-setup/README.md](README.md) — all clients
