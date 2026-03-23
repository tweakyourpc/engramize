#!/usr/bin/env python3
"""
FastMCP surface for the engramize scaffold.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

from engramize import __version__
from engramize.core.backend import InMemoryMemoryBackend
from engramize.core.schemas import Approval, CommitRequest, EvaluationRequest, VerificationRequest
from engramize.core.workflow import EngramizeWorkflow

try:
    from fastmcp import FastMCP
except ImportError:  # pragma: no cover - optional dependency path
    FastMCP = None


backend = InMemoryMemoryBackend()
workflow = EngramizeWorkflow(backend)


if FastMCP is not None:
    mcp = FastMCP("engramize")

    def tool():
        return mcp.tool()
else:  # pragma: no cover - optional dependency path
    mcp = None

    def tool():
        def decorator(func):
            return func
        return decorator


@tool()
def search_memories(query: str, limit: int = 5) -> str:
    hits = backend.search_memories(query, limit=limit)
    if not hits:
        return f"No memories found for '{query}'."
    return "\n".join(
        f"[score={hit.score}] {hit.title} key={hit.key} chunk={hit.chunk_id}"
        for hit in hits
    )


@tool()
def list_all_memories() -> str:
    memories = backend.list_memories()
    if not memories:
        return "No memories stored yet."
    return "\n".join(f"{memory.key}: {memory.title}" for memory in memories)


@tool()
def retrieve_chunk(key: str, chunk_id: int) -> str:
    chunk = backend.retrieve_chunk(key, chunk_id)
    if chunk is None:
        return "Chunk not found."
    return chunk.text


@tool()
def retrieve_memory(key: str) -> str:
    memory = backend.retrieve_memory(key)
    if memory is None:
        return "Memory not found."
    return memory.content


@tool()
def store_memory(key: str, content: str, title: str = "", tags: str = "") -> str:
    tag_list = [part.strip() for part in tags.split(",") if part.strip()] if tags else []
    stored = backend.store_memory(key=key, content=content, tags=tag_list, title=title or key)
    return f"Stored {stored.key} with {stored.chunk_count} chunks."


@tool()
def delete_memory(key: str) -> str:
    deleted = backend.delete_memory(key)
    return "Deleted." if deleted else "Memory not found."


@tool()
def evaluate_candidate(
    context: str,
    traditional_approach: str,
    failure: str,
    engram_solution: str,
    result: str,
    evidence: str = "",
    tags: str = "",
    title: str = "",
) -> str:
    payload = EvaluationRequest.from_dict(
        {
            "context": context,
            "traditional_approach": {
                "approach": traditional_approach,
                "failure": failure,
            },
            "engram_solution": engram_solution,
            "result": result,
            "evidence": [evidence] if evidence else [],
            "tags": [part.strip() for part in tags.split(",") if part.strip()],
            "title": title,
        }
    )
    evaluation = workflow.evaluate(payload)
    return json.dumps(evaluation.to_dict(), indent=2)


@tool()
def draft_memory(
    context: str,
    traditional_approach: str,
    failure: str,
    engram_solution: str,
    result: str,
    evidence: str = "",
    tags: str = "",
    title: str = "",
) -> str:
    payload = EvaluationRequest.from_dict(
        {
            "context": context,
            "traditional_approach": {
                "approach": traditional_approach,
                "failure": failure,
            },
            "engram_solution": engram_solution,
            "result": result,
            "evidence": [evidence] if evidence else [],
            "tags": [part.strip() for part in tags.split(",") if part.strip()],
            "title": title,
        }
    )
    draft = workflow.draft(payload)
    return json.dumps(draft.to_dict(), indent=2)


@tool()
def commit_memory_with_approval(
    draft_json: str,
    rendered_markdown: str,
    decision: str,
    approved: bool,
    target_key: str = "",
) -> str:
    draft_data = json.loads(draft_json)
    request = CommitRequest.from_dict(
        {
            "draft": draft_data,
            "rendered_markdown": rendered_markdown,
            "decision": decision,
            "approval": {
                "approved": approved,
                "actor": "mcp-user",
            },
            "target_key": target_key,
        }
    )
    result = workflow.commit(request)
    return json.dumps(result.to_dict(), indent=2)


@tool()
def verify_memory_commit(key: str, query: str) -> str:
    request = VerificationRequest(key=key, query=query)
    result = workflow.verify(request)
    return json.dumps(result.to_dict(), indent=2)


def generate_config() -> dict[str, object]:
    return {
        "mcpServers": {
            "engramize": {
                "command": sys.executable,
                "args": [os.path.abspath(__file__)],
            }
        }
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=f"engramize MCP server v{__version__}")
    parser.add_argument("--generate-config", action="store_true", help="Print MCP config JSON and exit.")
    args = parser.parse_args()

    if args.generate_config:
        print(json.dumps(generate_config(), indent=2))
        return

    if mcp is None:
        raise SystemExit("fastmcp is not installed. Install requirements.txt to run the MCP server.")

    mcp.run()


if __name__ == "__main__":
    main()
