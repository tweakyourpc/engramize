import pytest

from engramize.core.backend import InMemoryMemoryBackend
from engramize.core.memory_protocol import commit_draft, verify_commit
from engramize.core.schemas import CommitRequest, VerificationRequest


def _commit_payload(approved: bool) -> dict:
    return {
        "draft": {
            "title": "Verified Workflow Memory",
            "context": "A workflow problem worth preserving",
            "traditional_approach": {
                "approach": "Use the default path",
                "failure": "The default path failed under retries",
            },
            "engram_solution": "Use a staged path with direct verification",
            "result": "The workflow now succeeds reliably",
            "evidence": ["Repeated successfully"],
            "tags": ["workflow", "verification"],
            "proposed_key": "verified_workflow_memory",
        },
        "rendered_markdown": "# Verified Workflow Memory\n\nSuccess",
        "decision": "create",
        "approval": {
            "approved": approved,
            "actor": "tester",
        },
    }


def test_commit_requires_explicit_approval() -> None:
    backend = InMemoryMemoryBackend()
    request = CommitRequest.from_dict(_commit_payload(approved=False))

    with pytest.raises(PermissionError):
        commit_draft(request, backend)


def test_verify_commit_confirms_storage_and_search() -> None:
    backend = InMemoryMemoryBackend()
    commit_request = CommitRequest.from_dict(_commit_payload(approved=True))
    result = commit_draft(commit_request, backend)

    verification = verify_commit(
        VerificationRequest(key=result.key, query="workflow succeeds reliably"),
        backend,
    )

    assert verification.verified is True
    assert verification.search_hit is True
