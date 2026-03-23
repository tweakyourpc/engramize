"""
Schema models used across HTTP and MCP workflow paths.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


def _coerce_string(value: Any, field_name: str) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string")
    return value.strip()


def _coerce_string_list(value: Any, field_name: str) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        cleaned = value.strip()
        return [cleaned] if cleaned else []
    if not isinstance(value, list):
        raise ValueError(f"{field_name} must be a list of strings")

    result: list[str] = []
    for item in value:
        if not isinstance(item, str):
            raise ValueError(f"{field_name} must contain only strings")
        cleaned = item.strip()
        if cleaned:
            result.append(cleaned)
    return result


@dataclass(slots=True)
class DataModel:
    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class TraditionalApproach(DataModel):
    approach: str = ""
    failure: str = ""

    @classmethod
    def from_dict(cls, data: Any) -> "TraditionalApproach":
        if data is None:
            return cls()
        if not isinstance(data, dict):
            raise ValueError("traditional_approach must be an object")
        return cls(
            approach=_coerce_string(data.get("approach"), "traditional_approach.approach"),
            failure=_coerce_string(data.get("failure"), "traditional_approach.failure"),
        )


@dataclass(slots=True)
class EvaluationRequest(DataModel):
    context: str
    traditional_approach: TraditionalApproach
    engram_solution: str
    result: str
    evidence: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    title: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "EvaluationRequest":
        if not isinstance(data, dict):
            raise ValueError("request body must be an object")
        return cls(
            context=_coerce_string(data.get("context"), "context"),
            traditional_approach=TraditionalApproach.from_dict(data.get("traditional_approach")),
            engram_solution=_coerce_string(data.get("engram_solution"), "engram_solution"),
            result=_coerce_string(data.get("result"), "result"),
            evidence=_coerce_string_list(data.get("evidence"), "evidence"),
            tags=_coerce_string_list(data.get("tags"), "tags"),
            title=_coerce_string(data.get("title"), "title"),
        )


@dataclass(slots=True)
class DuplicateCandidate(DataModel):
    key: str
    title: str
    score: float
    snippet: str
    tags: list[str]
    recommendation: str = "review"


@dataclass(slots=True)
class EvaluationResult(DataModel):
    qualified: bool
    decision: str
    reason: str
    query: str
    duplicate_candidates: list[DuplicateCandidate] = field(default_factory=list)
    target_key: str | None = None


@dataclass(slots=True)
class DraftPayload(DataModel):
    title: str
    context: str
    traditional_approach: TraditionalApproach
    engram_solution: str
    result: str
    evidence: list[str]
    tags: list[str]
    proposed_key: str


@dataclass(slots=True)
class DraftResponse(DataModel):
    draft: DraftPayload
    rendered_markdown: str


@dataclass(slots=True)
class Approval(DataModel):
    approved: bool
    actor: str = "user"

    @classmethod
    def from_dict(cls, data: Any) -> "Approval":
        if not isinstance(data, dict):
            raise ValueError("approval must be an object")
        approved = data.get("approved")
        if not isinstance(approved, bool):
            raise ValueError("approval.approved must be a boolean")
        return cls(
            approved=approved,
            actor=_coerce_string(data.get("actor", "user"), "approval.actor") or "user",
        )


@dataclass(slots=True)
class CommitRequest(DataModel):
    draft: DraftPayload
    rendered_markdown: str
    decision: str
    approval: Approval
    target_key: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CommitRequest":
        if not isinstance(data, dict):
            raise ValueError("request body must be an object")
        draft_data = data.get("draft")
        if not isinstance(draft_data, dict):
            raise ValueError("draft must be an object")
        draft = DraftPayload(
            title=_coerce_string(draft_data.get("title"), "draft.title"),
            context=_coerce_string(draft_data.get("context"), "draft.context"),
            traditional_approach=TraditionalApproach.from_dict(draft_data.get("traditional_approach")),
            engram_solution=_coerce_string(draft_data.get("engram_solution"), "draft.engram_solution"),
            result=_coerce_string(draft_data.get("result"), "draft.result"),
            evidence=_coerce_string_list(draft_data.get("evidence"), "draft.evidence"),
            tags=_coerce_string_list(draft_data.get("tags"), "draft.tags"),
            proposed_key=_coerce_string(draft_data.get("proposed_key"), "draft.proposed_key"),
        )
        return cls(
            draft=draft,
            rendered_markdown=_coerce_string(data.get("rendered_markdown"), "rendered_markdown"),
            decision=_coerce_string(data.get("decision"), "decision"),
            approval=Approval.from_dict(data.get("approval")),
            target_key=_coerce_string(data.get("target_key"), "target_key") or None,
        )


@dataclass(slots=True)
class CommitResult(DataModel):
    committed: bool
    action: str
    key: str
    title: str


@dataclass(slots=True)
class VerificationRequest(DataModel):
    key: str
    query: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "VerificationRequest":
        if not isinstance(data, dict):
            raise ValueError("request body must be an object")
        return cls(
            key=_coerce_string(data.get("key"), "key"),
            query=_coerce_string(data.get("query"), "query"),
        )


@dataclass(slots=True)
class VerificationResult(DataModel):
    verified: bool
    direct_read: bool
    search_hit: bool
    top_hit_key: str | None = None
