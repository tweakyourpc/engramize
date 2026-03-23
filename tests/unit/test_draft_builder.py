from engramize.core.draft_builder import build_draft, render_markdown
from engramize.core.schemas import EvaluationRequest


def test_build_draft_generates_key_and_markdown() -> None:
    request = EvaluationRequest.from_dict(
        {
            "context": "A difficult migration under unstable input conditions",
            "traditional_approach": {
                "approach": "Use the default migration path",
                "failure": "It failed on partial records",
            },
            "engram_solution": "Use a staged workflow with explicit validation",
            "result": "The migration now completes reliably across retries",
            "evidence": ["Repeated successfully across multiple runs"],
            "tags": ["migration", "workflow"],
        }
    )

    draft = build_draft(request)
    rendered = render_markdown(draft)

    assert draft.proposed_key == "the_migration_now_completes_reliably_across_retries"
    assert "## Context" in rendered
    assert "## Evidence" in rendered
