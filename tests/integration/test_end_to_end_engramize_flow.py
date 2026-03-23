from engramize.core.backend import InMemoryMemoryBackend
from engramize.core.schemas import Approval, CommitRequest, EvaluationRequest, VerificationRequest
from engramize.core.workflow import EngramizeWorkflow


def test_end_to_end_engramize_flow() -> None:
    backend = InMemoryMemoryBackend()
    workflow = EngramizeWorkflow(backend)

    request = EvaluationRequest.from_dict(
        {
            "context": "Recover a reusable workflow after a failed standard path",
            "traditional_approach": {
                "approach": "Use the standard integration path",
                "failure": "The standard path failed on partial records",
            },
            "engram_solution": "Use a staged workflow with explicit verification",
            "result": "The integration now completes reliably and is easy to verify",
            "evidence": ["Repeated successfully across several attempts"],
            "tags": ["integration", "workflow"],
        }
    )

    evaluation = workflow.evaluate(request)
    assert evaluation.qualified is True
    assert evaluation.decision in {"create", "needs_review", "update"}

    draft = workflow.draft(request)
    commit_result = workflow.commit(
        CommitRequest(
            draft=draft.draft,
            rendered_markdown=draft.rendered_markdown,
            decision="create",
            approval=Approval(approved=True, actor="integration-test"),
        )
    )
    verification = workflow.verify(
        VerificationRequest(
            key=commit_result.key,
            query="integration completes reliably verify",
        )
    )

    assert commit_result.committed is True
    assert verification.verified is True
