"""
Candidate evaluation and duplicate review logic.
"""
from __future__ import annotations

from dataclasses import dataclass

from .backend import MemoryBackend
from .schemas import DuplicateCandidate, EvaluationRequest, EvaluationResult


@dataclass(slots=True)
class EvaluationPolicy:
    review_threshold: float = 0.25
    update_threshold: float = 0.5
    max_duplicate_candidates: int = 5


def build_semantic_query(request: EvaluationRequest) -> str:
    parts = [
        request.context,
        request.traditional_approach.failure,
        request.engram_solution,
        request.result,
    ]
    return " ".join(part for part in parts if part).strip()


def qualify_candidate(request: EvaluationRequest) -> tuple[bool, str]:
    signals: list[str] = []

    if request.traditional_approach.failure and request.engram_solution:
        signals.append("standard path failed and a replacement approach was used")
    if request.evidence:
        signals.append("the result has concrete evidence")
    if len(request.result.split()) >= 6:
        signals.append("the result is specific enough to be reusable")

    if signals:
        return True, "; ".join(signals)
    return False, "candidate is too routine or underspecified to store"


def find_duplicate_candidates(
    request: EvaluationRequest,
    backend: MemoryBackend,
    policy: EvaluationPolicy,
) -> tuple[str, list[DuplicateCandidate]]:
    query = build_semantic_query(request)
    hits = backend.search_memories(query, limit=policy.max_duplicate_candidates)
    candidates = [
        DuplicateCandidate(
            key=hit.key,
            title=hit.title,
            score=hit.score,
            snippet=hit.snippet,
            tags=hit.tags,
            recommendation="review",
        )
        for hit in hits
    ]
    return query, candidates


def decide_commit_action(
    qualified: bool,
    duplicate_candidates: list[DuplicateCandidate],
    policy: EvaluationPolicy,
) -> tuple[str, str, str | None]:
    if not qualified:
        return "abort", "candidate did not pass qualification", None
    if not duplicate_candidates:
        return "create", "no near-duplicate was found", None

    top_candidate = duplicate_candidates[0]
    if top_candidate.score >= policy.update_threshold:
        return "update", "a close memory already exists", top_candidate.key
    if top_candidate.score >= policy.review_threshold:
        return "needs_review", "possible overlap found; user review is required", top_candidate.key
    return "create", "existing memories are not similar enough to block a new draft", None


def evaluate_candidate(
    request: EvaluationRequest,
    backend: MemoryBackend,
    policy: EvaluationPolicy | None = None,
) -> EvaluationResult:
    resolved_policy = policy or EvaluationPolicy()
    qualified, qualification_reason = qualify_candidate(request)
    query, duplicates = find_duplicate_candidates(request, backend, resolved_policy)
    decision, decision_reason, target_key = decide_commit_action(
        qualified,
        duplicates,
        resolved_policy,
    )
    reason = qualification_reason if not qualified else decision_reason
    return EvaluationResult(
        qualified=qualified,
        decision=decision,
        reason=reason,
        query=query,
        duplicate_candidates=duplicates,
        target_key=target_key,
    )
