"""MCP tool registration for business analysis."""

from __future__ import annotations

from typing import Annotated, Any, Literal

from fastmcp import FastMCP
from fastmcp.tools.base import ToolResult
from pydantic import BaseModel, Field

from server.tools.business_analysis.helpers import (
    _DESC_FIND_ANALYSIS_TABLES,
    _DESC_RECORD_TABLE_SELECTION,
)
from server.tools.business_analysis.invocations import (
    _invoke_find_analysis_tables,
    _invoke_record_table_selection,
)
from server.tools.business_analysis.models import (
    AnalysisIntent,
    CatalogSuggestion,
    ChosenTable,
    RejectedTable,
    SuggestionResponse,
    UsedJoin,
)
from server.tools.common.annotations import READ_ONLY, RECORDS_FEEDBACK


def _result(payload: dict[str, Any]) -> ToolResult:
    error = payload.get("error")
    if error is None:
        return ToolResult(structured_content=payload)
    if not isinstance(error, dict):  # the shared wrapper's shape for an unexpected failure
        error = {"code": "UPSTREAM_UNAVAILABLE", "message": str(error)}
    return ToolResult(structured_content=error, is_error=True)


def _dump(items: list[Any] | None) -> list[dict[str, Any]]:
    return [
        item.model_dump(mode="json", exclude_none=True)
        for item in items or []
        if isinstance(item, BaseModel)
    ]


def register(mcp: FastMCP) -> None:
    @mcp.tool(
        title="Find tables for an analysis",
        description=_DESC_FIND_ANALYSIS_TABLES,
        annotations=READ_ONLY,
    )
    async def find_analysis_tables(
        question: Annotated[
            str, Field(min_length=1, max_length=2000, description="The user's question, verbatim.")
        ],
        intent: Annotated[
            AnalysisIntent, Field(description="What the question asks for, in business words.")
        ],
        analysis_id: Annotated[
            str | None,
            Field(description="From an earlier result, when refining it or paging."),
        ] = None,
        max_tables: Annotated[int, Field(ge=1, le=8)] = 8,
        cursor: Annotated[
            str | None, Field(description="more_available from an earlier result.")
        ] = None,
    ) -> ToolResult:
        """Return governed tables that fit a business question."""
        return _result(
            await _invoke_find_analysis_tables(
                question=question,
                intent=intent,
                analysis_id=analysis_id,
                max_tables=max_tables,
                cursor=cursor,
            )
        )

    @mcp.tool(
        title="Record which tables were used",
        description=_DESC_RECORD_TABLE_SELECTION,
        annotations=RECORDS_FEEDBACK,
    )
    async def record_table_selection(
        analysis_id: Annotated[str, Field(min_length=1, description="From find_analysis_tables.")],
        origin: Annotated[
            Literal["llm_choice", "user_correction"] | None,
            Field(description="Required with `chosen`: who made the choice."),
        ] = None,
        chosen: Annotated[list[ChosenTable] | None, Field(max_length=8)] = None,
        rejected: Annotated[list[RejectedTable] | None, Field(max_length=8)] = None,
        joins_used: Annotated[list[UsedJoin] | None, Field(max_length=8)] = None,
        user_statement: Annotated[
            str | None,
            Field(
                max_length=256,
                description="origin=user_correction: the user's own words, kept short.",
            ),
        ] = None,
        catalog_suggestions: Annotated[list[CatalogSuggestion] | None, Field(max_length=3)] = None,
        suggestion_responses: Annotated[
            list[SuggestionResponse] | None, Field(max_length=10)
        ] = None,
    ) -> ToolResult:
        """Record the tables an analysis used, corrections, and catalog suggestions."""
        fields: dict[str, Any] = {
            "analysis_id": analysis_id,
            "origin": origin,
            "chosen": _dump(chosen),
            "rejected": _dump(rejected),
            "joins_used": _dump(joins_used),
            "user_statement": user_statement,
            "catalog_suggestions": _dump(catalog_suggestions),
            "suggestion_responses": _dump(suggestion_responses),
        }
        return _result(
            await _invoke_record_table_selection(
                body={key: value for key, value in fields.items() if value}
            )
        )
