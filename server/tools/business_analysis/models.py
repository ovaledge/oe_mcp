"""Input models for the business analysis tools.

``AnalysisIntent`` mirrors ``contracts/business_retrieval_intent.v1.json``, which the Edgi data
service generates from its own model. A test compares the two, so the limits cannot drift apart.
"""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Phrase = Annotated[str, Field(min_length=1, max_length=160)]
ShortText = Annotated[str, Field(min_length=1, max_length=100)]
Value = Annotated[str, Field(min_length=1, max_length=200)]
ObjectId = Annotated[int, Field(gt=0)]
Name = Annotated[str, Field(min_length=1, max_length=256)]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class AnalysisConcept(_Strict):
    role: Literal["entity", "measure", "dimension", "time", "supporting"]
    terms: list[str] = Field(
        min_length=1, max_length=4, description="Business words for it, best first."
    )
    question_phrase: Phrase | None = Field(
        default=None, description="The user's own words for this concept."
    )


class AnalysisValueFilter(_Strict):
    concept: ShortText
    value: Value
    condition: Literal["equals", "present", "absent"] = "equals"
    question_span: Phrase | None = None


class AnalysisCondition(_Strict):
    kind: Literal["presence", "state", "relation", "pair", "output_labels"]
    question_span: Phrase
    field: ShortText | None = None
    fields: list[str] = Field(default_factory=list, max_length=2)
    polarity: Literal["present", "absent"] | None = None
    value: Value | None = None
    labels: list[str] = Field(default_factory=list, max_length=8)
    use: Literal["grouping", "filter"] | None = None


class AnalysisIntent(_Strict):
    operation: ShortText = Field(description="What to compute, e.g. sum, count, trend, rank.")
    concepts: list[AnalysisConcept] = Field(min_length=1, max_length=6)
    value_filters: list[AnalysisValueFilter] = Field(
        default_factory=list, max_length=8, description="Only filters the user stated."
    )
    conditions: list[AnalysisCondition] = Field(default_factory=list, max_length=6)
    schema_name: str | None = None
    connection_name: str | None = None


class ChosenTable(_Strict):
    object_id: ObjectId
    concepts: list[Phrase] = Field(
        min_length=1, max_length=6, description="Business concepts this table answered."
    )


class RejectedTable(_Strict):
    object_id: ObjectId
    reason: Value | None = None


class JoinSide(_Strict):
    object_id: ObjectId
    column: Name
    # The pack names the table for reading; OvalEdge needs only the id.
    table: Name | None = Field(default=None, exclude=True)


class UsedJoin(_Strict):
    left: JoinSide
    right: JoinSide


class CatalogSuggestion(_Strict):
    kind: Literal["link_term", "add_synonym", "define_term", "new_term", "add_description"]
    object_id: ObjectId = Field(description="A table from the pack the gap was found on.")
    column: Name | None = Field(default=None, description="Required for link_term.")
    term: Name | None = Field(
        default=None, description="Glossary term name; not used for add_description."
    )
    value: Value | None = Field(
        default=None, description="The synonym, definition or description text."
    )
    question_phrase: Phrase | None = None
    reason: Value | None = None


class SuggestionResponse(_Strict):
    suggestion_id: Annotated[str, Field(min_length=1, max_length=64)]
    response: Literal["agreed", "declined", "acted", "ticketed"]
    action_ref: Annotated[str, Field(min_length=1, max_length=64)] | None = Field(
        default=None, description="Term or ticket id for acted / ticketed."
    )
