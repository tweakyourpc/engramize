from engramize.core.backend import InMemoryMemoryBackend
from engramize.core.evaluation import evaluate_candidate
from engramize.core.schemas import EvaluationRequest


def test_evaluation_recommends_update_for_close_duplicate() -> None:
    backend = InMemoryMemoryBackend()
    backend.store_memory(
        key="calendar_fix",
        title="Calendar Sync Fix",
        tags=["workflow", "memory"],
        content=(
            "Context about a calendar sync issue.\n\n"
            "The normal approach failed because the upstream payload was incomplete.\n\n"
            "A replacement workflow fixed the issue and provided clear verification."
        ),
    )

    request = EvaluationRequest.from_dict(
        {
            "context": "Calendar sync issue under partial upstream payloads",
            "traditional_approach": {
                "approach": "Use the standard sync path",
                "failure": "The upstream payload was incomplete",
            },
            "engram_solution": "Use a replacement workflow with explicit verification",
            "result": "The workflow now stores and verifies the sync result reliably",
            "evidence": ["Verified with a repeatable run"],
            "tags": ["workflow", "memory"],
        }
    )

    result = evaluate_candidate(request, backend)

    assert result.qualified is True
    assert result.decision == "update"
    assert result.target_key == "calendar_fix"


def test_evaluation_rejects_low_signal_candidate() -> None:
    backend = InMemoryMemoryBackend()
    request = EvaluationRequest.from_dict(
        {
            "context": "Small tweak",
            "traditional_approach": {},
            "engram_solution": "",
            "result": "Done",
            "evidence": [],
            "tags": [],
        }
    )

    result = evaluate_candidate(request, backend)

    assert result.qualified is False
    assert result.decision == "abort"
