"""
Approval-gated commit and verification helpers.
"""
from __future__ import annotations

from .backend import MemoryBackend
from .schemas import CommitRequest, CommitResult, VerificationRequest, VerificationResult

APPROVAL_PROMPT = "This bridges an industry gap - should I commit this memory?"


def require_approval(request: CommitRequest) -> None:
    if not request.approval.approved:
        raise PermissionError("Explicit approval is required before commit.")


def commit_draft(request: CommitRequest, backend: MemoryBackend) -> CommitResult:
    require_approval(request)
    if request.decision not in {"create", "update"}:
        raise ValueError("decision must be 'create' or 'update'")

    key = request.target_key or request.draft.proposed_key
    stored = backend.store_memory(
        key=key,
        content=request.rendered_markdown,
        tags=request.draft.tags,
        title=request.draft.title,
    )
    return CommitResult(
        committed=True,
        action=request.decision,
        key=stored.key,
        title=stored.title,
    )


def verify_commit(
    request: VerificationRequest,
    backend: MemoryBackend,
    limit: int = 5,
) -> VerificationResult:
    direct_read = backend.retrieve_memory(request.key) is not None
    hits = backend.search_memories(request.query, limit=limit)
    search_hit = any(hit.key == request.key for hit in hits)
    top_hit_key = hits[0].key if hits else None
    return VerificationResult(
        verified=direct_read and search_hit,
        direct_read=direct_read,
        search_hit=search_hit,
        top_hit_key=top_hit_key,
    )
