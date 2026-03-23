"""
High-level workflow orchestration.
"""
from __future__ import annotations

from .backend import MemoryBackend
from .draft_builder import build_draft, render_markdown
from .evaluation import EvaluationPolicy, evaluate_candidate
from .memory_protocol import commit_draft, verify_commit
from .schemas import CommitRequest, DraftResponse, EvaluationRequest, EvaluationResult, VerificationRequest, VerificationResult


class EngramizeWorkflow:
    def __init__(self, backend: MemoryBackend, policy: EvaluationPolicy | None = None) -> None:
        self._backend = backend
        self._policy = policy or EvaluationPolicy()

    def evaluate(self, request: EvaluationRequest) -> EvaluationResult:
        return evaluate_candidate(request, backend=self._backend, policy=self._policy)

    def draft(self, request: EvaluationRequest) -> DraftResponse:
        draft = build_draft(request)
        return DraftResponse(draft=draft, rendered_markdown=render_markdown(draft))

    def commit(self, request: CommitRequest):
        return commit_draft(request, backend=self._backend)

    def verify(self, request: VerificationRequest) -> VerificationResult:
        return verify_commit(request, backend=self._backend)
