"""Full MCP surface inventory via in-process Client."""

from __future__ import annotations

from unittest.mock import AsyncMock

import pytest
from fastmcp.client import Client

from server.app import create_mcp
from server.constants import DOCS_RESOURCE_URI_PREFIX
from server.docs.loader import DOCS_DIR
from server.mcp_surface import (
    MCP_OVALEDGE_RESOURCE_TEMPLATES,
    MCP_TOOL_NAMES,
    MCP_UI_RESOURCE_URIS,
    MCP_WORKFLOW_PROMPT_NAMES,
)


@pytest.fixture
def mcp_client(mock_oe_client: AsyncMock):  # noqa: ARG001
    return create_mcp()

_FEEDBACK_ONLY_TOOLS = frozenset({"record_table_selection"})


class TestMcpSurfaceInventory:
    async def test_list_tools_matches_expected_set(self, mcp_client) -> None:
        async with Client(mcp_client) as client:
            tools = await client.list_tools()
        names = {t.name for t in tools}
        assert names == MCP_TOOL_NAMES

    async def test_every_tool_exposes_a_human_readable_title(self, mcp_client) -> None:
        """Business users see title in MCP clients — keep the surface consistent."""
        async with Client(mcp_client) as client:
            tools = await client.list_tools()
        missing = sorted(t.name for t in tools if not (t.title or "").strip())
        assert not missing, f"tools without a title: {missing}"
        snake_cased = sorted(t.name for t in tools if (t.title or "") == t.name)
        assert not snake_cased, f"title must be human-readable, not the tool name: {snake_cased}"
        titles = [t.title for t in tools]
        assert len(set(titles)) == len(titles), f"duplicate tool titles: {sorted(titles)}"

    async def test_side_effect_annotations_match_the_confirm_gate(self, mcp_client) -> None:
        """read_only_hint must agree with whether the tool is a governed write.

        Clients use these hints to auto-approve reads. A tool behind the
        write_confirmed_by_user gate mutates governance state and must never
        advertise itself as read-only.
        """
        async with Client(mcp_client) as client:
            tools = await client.list_tools()

        wrong: list[str] = []
        for tool in tools:
            assert tool.annotations is not None, f"{tool.name} has no annotations"
            properties = (tool.input_schema or {}).get("properties", {})
            is_governed_write = "write_confirmed_by_user" in properties
            read_only = bool(tool.annotations.read_only_hint)
            if tool.name in _FEEDBACK_ONLY_TOOLS:
                # Stores feedback, never catalog data: no confirm gate, but not a read either.
                assert not is_governed_write and not read_only
                assert tool.annotations.destructive_hint is False
                continue
            if is_governed_write == read_only:
                wrong.append(
                    f"{tool.name}: governed_write={is_governed_write} "
                    f"read_only_hint={read_only}"
                )
        assert not wrong, "side-effect annotations disagree with the confirm gate:\n" + "\n".join(
            wrong
        )

        for tool in tools:
            if tool.annotations.read_only_hint:
                assert tool.annotations.destructive_hint is False, (
                    f"{tool.name} is read-only but flagged destructive"
                )
            assert tool.annotations.open_world_hint is False, (
                f"{tool.name} must advertise a bounded OvalEdge tenant "
                f"(openWorldHint=false) for directory review"
            )

    async def test_list_prompts_matches_expected_set(self, mcp_client) -> None:
        async with Client(mcp_client) as client:
            prompts = await client.list_prompts()
        names = {p.name for p in prompts}
        assert names == MCP_WORKFLOW_PROMPT_NAMES

    async def test_list_resources_includes_ovaledge_and_docs(self, mcp_client) -> None:
        async with Client(mcp_client) as client:
            resources = await client.list_resources()
            templates = await client.list_resource_templates()
        uris = {str(r.uri) for r in resources}
        template_uris = {str(t.uri_template) for t in templates}
        for template in MCP_OVALEDGE_RESOURCE_TEMPLATES:
            prefix = template.split("{")[0]
            assert any(u.startswith(prefix) for u in uris) or template in template_uris, (
                f"missing resource family for {template}"
            )
        for md in DOCS_DIR.glob("*.md"):
            doc_uri = f"{DOCS_RESOURCE_URI_PREFIX}/{md.stem}"
            assert doc_uri in uris
        for uri in MCP_UI_RESOURCE_URIS:
            assert uri in uris, f"missing MCP Apps UI resource {uri}"
