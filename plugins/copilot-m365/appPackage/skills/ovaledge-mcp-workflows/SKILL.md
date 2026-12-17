---
name: ovaledge-mcp-workflows
description: >
  Route OvalEdge MCP work through the canonical playbooks. Use when the user
  asks about catalog assets, governance, knowledge, native grants, catalog
  permissions, data quality, or service requests.
---

# OvalEdge MCP routing

Before multi-step catalog, governance, access, DQ, or governed-write work, read
the MCP resource `docs://ovaledge/mcp_workflows`. Do **not** invent alternate
tool sequences. Present `formattedResponse` when a tool returns it. Never show
`ovaledge://` URIs; use `navLink` or `redirectUrl`.

## Intent → tool

| Intent | Tool |
|--------|------|
| Org knowledge / OvalEdge product how-to | `knowledge_search` |
| Find physical / catalog assets | `asset_explorer`, then `asset_details` after a shortlist |
| Native DB/BI grants (RDAM) | `access_explorer` `operation=source_system_access` — never fall back to explorer |
| Catalog permissions (OvalEdge user/role grants) | `access_explorer` `operation=catalog_access` |
| File access / content-change / DQ-recommendation tickets | `create_service_request` |
| Ambiguous “who has access” | Ask the user to pick native vs catalog permissions (`resolve_object_access`); call no access tools until they answer |

First-person inventory without a named principal (“what tables can I see?”) →
`asset_explorer`, not `access_explorer`.

## Governed writes

Preview first. Show the preview. Wait for explicit user approval. Only then
repeat with `write_confirmed_by_user=true` and the confirmation token. Never
set that flag before approval.

## Auth

This plugin talks to the remote OvalEdge gateway at
`https://mcpgateway.ovaledge.cloud/mcp` (`AUTH_MODE=remote`). GitHub Copilot
uses OAuth Connect. Do not put Okta client secrets or `X-OvalEdge-*` headers
in `mcp.json`. VS Code loopback callbacks use port **8790**
(`http://localhost:8790/callback` and `http://127.0.0.1:8790/callback`).
