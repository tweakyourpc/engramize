from engramize.core.backend import InMemoryMemoryBackend
from webui import create_app


def test_workflow_endpoints_round_trip() -> None:
    app = create_app(InMemoryMemoryBackend())
    client = app.test_client()

    candidate = {
        "context": "A durable workflow fix under partial input failures",
        "traditional_approach": {
            "approach": "Use the default sync path",
            "failure": "The default path failed under partial payloads",
        },
        "engram_solution": "Use a staged workflow with verification",
        "result": "The workflow now completes reliably with verification",
        "evidence": ["Verified by repeated local runs"],
        "tags": ["workflow", "verification"],
    }

    evaluate_response = client.post("/api/evaluate", json=candidate)
    assert evaluate_response.status_code == 200
    assert evaluate_response.get_json()["qualified"] is True

    draft_response = client.post("/api/draft", json=candidate)
    assert draft_response.status_code == 200
    draft_json = draft_response.get_json()

    commit_response = client.post(
        "/api/commit",
        json={
            "draft": draft_json["draft"],
            "rendered_markdown": draft_json["rendered_markdown"],
            "decision": "create",
            "approval": {
                "approved": True,
                "actor": "api-test",
            },
        },
    )
    assert commit_response.status_code == 200
    key = commit_response.get_json()["key"]

    verify_response = client.post(
        "/api/verify",
        json={
            "key": key,
            "query": "workflow completes reliably verification",
        },
    )
    assert verify_response.status_code == 200
    assert verify_response.get_json()["verified"] is True
