"""Invocation logic for the business analysis tools: thin calls to OvalEdge."""

from __future__ import annotations

from typing import Any

from server.client import OvalEdgeError
from server.constants import MCP_PATH_ANALYSIS_CANDIDATES, MCP_PATH_ANALYSIS_SELECTION
from server.tools.business_analysis.helpers import analysis_error
from server.tools.business_analysis.models import AnalysisIntent
from server.tools.common import ovaledge_client
from server.tools.common.tool_logging import logged_tool_invocation


async def _post(path: str, body: dict[str, Any]) -> dict[str, Any]:
    try:
        async with ovaledge_client() as client:
            result = await client.post(path, body)
    except OvalEdgeError as exc:
        return {"error": analysis_error(exc)}
    data = result.get("data") if isinstance(result, dict) else None
    if not isinstance(data, dict):
        return {
            "error": {
                "code": "UPSTREAM_UNAVAILABLE",
                "message": "OvalEdge returned an unexpected response.",
            }
        }
    return data


@logged_tool_invocation
async def _invoke_find_analysis_tables(
    question: str,
    intent: AnalysisIntent,
    analysis_id: str | None,
    max_tables: int,
    cursor: str | None,
) -> dict[str, Any]:
    body: dict[str, Any] = {
        "question": question,
        "intent": intent.model_dump(mode="json", exclude_none=True),
        "max_tables": max_tables,
    }
    if analysis_id:
        body["analysis_id"] = analysis_id
    if cursor:
        body["cursor"] = cursor
    return await _post(MCP_PATH_ANALYSIS_CANDIDATES, body)


@logged_tool_invocation
async def _invoke_record_table_selection(body: dict[str, Any]) -> dict[str, Any]:
    return await _post(MCP_PATH_ANALYSIS_SELECTION, body)
