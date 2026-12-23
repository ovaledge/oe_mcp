# OvalEdge

Search, govern, and document your OvalEdge data catalog with AI. This plugin packages skills that teach Claude when and how to use the OvalEdge MCP connector already listed in the Claude directory.

OvalEdge is a data catalog and governance platform. After you install the plugin and connect the OvalEdge connector, Claude can search catalog assets, trace lineage, review crawl changes, look up organizational knowledge, check access, and help with glossary, tags, service requests, and data quality.

## What it does

- Find data: search tables, columns, reports, and other assets, then open full asset details.
- Trace lineage: see where data comes from and what depends on it.
- Track change: review what changed in a data source between catalog crawls.
- Look up knowledge: search organizational knowledge and OvalEdge product documentation.
- Check access: see who can access an object through catalog permissions or native grants.
- Improve governance: create glossary terms, tags, and service requests, and update descriptions, critical data element links, governance roles, and custom fields.
- Manage data quality: get help drafting, validating, and creating data quality rules.

Anything that changes the catalog is shown as a preview first. Nothing is saved until the signed-in user confirms.

## Install

In Claude Code 2.1.275 or later:

```
/plugin install ovaledge --marketplace ovaledge/oe_mcp
```

Or from a shell:

```
claude plugin marketplace add ovaledge/oe_mcp
claude plugin install ovaledge@ovaledge-mcp
```

For a local checkout of this repository, load the plugin folder directly:

```
claude --plugin-dir plugins/claude-ovaledge
```

## Use it

1. Install the plugin.
2. Connect the OvalEdge connector at `https://mcpgateway.ovaledge.cloud/mcp` and sign in.
3. Ask Claude in plain language.

Example prompts:

- Find certified customer tables in OvalEdge.
- Show lineage for the orders table.
- What changed in the warehouse schema since the last crawl?
- Who can access the payroll report?
- Create a glossary term for active customer.

## Data

This plugin does not store catalog data itself. When Claude calls a tool, the OvalEdge MCP server at `mcpgateway.ovaledge.cloud` receives the fields needed for that request, such as search text, object IDs, and values the user asked to change. Requests run with the signed-in user's OvalEdge permissions. Authentication uses the connector sign-in flow. Do not put API keys or other secrets in this repository.

## Connector

The plugin points at the same remote MCP server as the OvalEdge connector listing:

`https://mcpgateway.ovaledge.cloud/mcp`

Sign-in is required.

## Validate

From the `oe_mcp` repository root:

```
claude plugin validate plugins/claude-ovaledge --profile directory --strict
```

Then submit at https://claude.ai/directory/manage as a Plugin bundle. Use repository `ovaledge/oe_mcp` and plugin path `plugins/claude-ovaledge`.
