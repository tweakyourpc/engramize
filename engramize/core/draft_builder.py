"""
Draft payload generation and markdown rendering.
"""
from __future__ import annotations

import re

from .schemas import DraftPayload, EvaluationRequest


def _truncate_words(text: str, word_limit: int = 10) -> str:
    words = [word for word in text.split() if word]
    if not words:
        return "Untitled Memory"
    return " ".join(words[:word_limit]).strip()


def generate_title(request: EvaluationRequest) -> str:
    if request.title:
        return request.title
    if request.result:
        return _truncate_words(request.result)
    if request.context:
        return _truncate_words(request.context)
    return "Untitled Memory"


def generate_key(title: str) -> str:
    key = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")
    return key or "untitled_memory"


def build_draft(request: EvaluationRequest) -> DraftPayload:
    title = generate_title(request)
    return DraftPayload(
        title=title,
        context=request.context,
        traditional_approach=request.traditional_approach,
        engram_solution=request.engram_solution,
        result=request.result,
        evidence=list(request.evidence),
        tags=list(request.tags),
        proposed_key=generate_key(title),
    )


def render_markdown(draft: DraftPayload) -> str:
    evidence_lines = "\n".join(f"- {item}" for item in draft.evidence) if draft.evidence else "- None"
    tags_line = ", ".join(draft.tags) if draft.tags else "none"
    return "\n".join(
        [
            f"# {draft.title}",
            "",
            "## Context",
            draft.context or "Not provided.",
            "",
            "## Traditional Approach",
            f"- Approach: {draft.traditional_approach.approach or 'Not provided.'}",
            f"- Failure: {draft.traditional_approach.failure or 'Not provided.'}",
            "",
            "## Engramize Solution",
            draft.engram_solution or "Not provided.",
            "",
            "## Result",
            draft.result or "Not provided.",
            "",
            "## Evidence",
            evidence_lines,
            "",
            "## Tags",
            tags_line,
            "",
            f"**Proposed Key:** `{draft.proposed_key}`",
        ]
    )
