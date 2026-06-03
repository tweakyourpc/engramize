"""
Flask HTTP surface for the engramize scaffold.
"""
from __future__ import annotations

import os
from datetime import datetime, timezone

from flask import Flask, jsonify, render_template, request

from engramize import __version__
from engramize.core.backend import InMemoryMemoryBackend
from engramize.core.memory_protocol import APPROVAL_PROMPT
from engramize.core.schemas import CommitRequest, EvaluationRequest, VerificationRequest
from engramize.core.workflow import EngramizeWorkflow

STARTED_AT = datetime.now(timezone.utc).isoformat()


def create_app(backend: InMemoryMemoryBackend | None = None) -> Flask:
    app = Flask(__name__)
    app.config["SERVICE_HOST"] = os.getenv("ENGRAMIZE_HOST", "0.0.0.0")
    app.config["SERVICE_PORT"] = int(os.getenv("ENGRAMIZE_PORT", "5000"))
    memory_backend = backend or InMemoryMemoryBackend()
    workflow = EngramizeWorkflow(memory_backend)

    def handle_error(exc: Exception):
        if isinstance(exc, PermissionError):
            return jsonify({"error": str(exc)}), 403
        if isinstance(exc, ValueError):
            return jsonify({"error": str(exc)}), 400
        return jsonify({"error": str(exc)}), 500

    @app.route("/")
    def index():
        stats = memory_backend.stats()
        return render_template(
            "index.html",
            version=__version__,
            stats=stats,
            approval_prompt=APPROVAL_PROMPT,
        )

    @app.route("/api/search")
    def api_search():
        query = request.args.get("q", "").strip()
        limit = min(max(request.args.get("limit", 5, type=int), 1), 20)
        return jsonify([hit.to_dict() for hit in memory_backend.search_memories(query, limit=limit)])

    @app.route("/api/chunk/<path:key>/<int:chunk_id>")
    def api_chunk(key: str, chunk_id: int):
        chunk = memory_backend.retrieve_chunk(key, chunk_id)
        if chunk is None:
            return jsonify({"error": "Chunk not found"}), 404
        return jsonify(chunk.to_dict())

    @app.route("/api/memory/<path:key>")
    def api_memory(key: str):
        memory = memory_backend.retrieve_memory(key)
        if memory is None:
            return jsonify({"error": "Memory not found"}), 404
        return jsonify(memory.to_dict())

    @app.route("/api/memory", methods=["POST"])
    def api_create_memory():
        try:
            data = request.get_json(force=True)
            key = str(data.get("key", "")).strip()
            content = str(data.get("content", "")).strip()
            title = str(data.get("title", "")).strip() or key
            tags = data.get("tags", [])
            if isinstance(tags, str):
                tags = [part.strip() for part in tags.split(",") if part.strip()]
            if not key or not content:
                raise ValueError("key and content are required")
            stored = memory_backend.store_memory(key=key, content=content, tags=tags, title=title)
            return jsonify(stored.to_dict()), 201
        except Exception as exc:  # pragma: no cover - shared error branch
            return handle_error(exc)

    @app.route("/api/memory/<path:key>", methods=["PUT"])
    def api_update_memory(key: str):
        try:
            data = request.get_json(force=True)
            content = str(data.get("content", "")).strip()
            title = str(data.get("title", "")).strip() or key
            tags = data.get("tags", [])
            if isinstance(tags, str):
                tags = [part.strip() for part in tags.split(",") if part.strip()]
            if not content:
                raise ValueError("content is required")
            stored = memory_backend.store_memory(key=key, content=content, tags=tags, title=title)
            return jsonify(stored.to_dict())
        except Exception as exc:  # pragma: no cover - shared error branch
            return handle_error(exc)

    @app.route("/api/memory/<path:key>", methods=["DELETE"])
    def api_delete_memory(key: str):
        deleted = memory_backend.delete_memory(key)
        if not deleted:
            return jsonify({"error": "Memory not found"}), 404
        return jsonify({"deleted": True})

    @app.route("/api/stats")
    def api_stats():
        return jsonify(memory_backend.stats())

    @app.route("/api/evaluate", methods=["POST"])
    def api_evaluate():
        try:
            payload = EvaluationRequest.from_dict(request.get_json(force=True))
            result = workflow.evaluate(payload)
            return jsonify(result.to_dict())
        except Exception as exc:  # pragma: no cover - shared error branch
            return handle_error(exc)

    @app.route("/api/draft", methods=["POST"])
    def api_draft():
        try:
            payload = EvaluationRequest.from_dict(request.get_json(force=True))
            draft = workflow.draft(payload)
            return jsonify(draft.to_dict())
        except Exception as exc:  # pragma: no cover - shared error branch
            return handle_error(exc)

    @app.route("/api/commit", methods=["POST"])
    def api_commit():
        try:
            payload = CommitRequest.from_dict(request.get_json(force=True))
            result = workflow.commit(payload)
            return jsonify(result.to_dict())
        except Exception as exc:  # pragma: no cover - shared error branch
            return handle_error(exc)

    @app.route("/api/verify", methods=["POST"])
    def api_verify():
        try:
            payload = VerificationRequest.from_dict(request.get_json(force=True))
            result = workflow.verify(payload)
            return jsonify(result.to_dict())
        except Exception as exc:  # pragma: no cover - shared error branch
            return handle_error(exc)

    @app.route("/whoami")
    def whoami():
        return jsonify(
            {
                "service": "engramize-webui",
                "version": __version__,
                "pid": os.getpid(),
                "startedAt": STARTED_AT,
                "host": app.config["SERVICE_HOST"],
                "port": app.config["SERVICE_PORT"],
            }
        )

    @app.route("/health")
    def health():
        return jsonify(
            {
                "status": "ok",
                "backend": "in-memory",
                "total_memories": memory_backend.stats()["total_memories"],
            }
        )

    return app


app = create_app()


def main() -> None:
    app.run(
        host=app.config["SERVICE_HOST"],
        port=app.config["SERVICE_PORT"],
        debug=False,
    )


if __name__ == "__main__":
    main()
