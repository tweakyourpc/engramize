# engramize

`engramize` is a standalone scaffold for an evaluation-driven memory workflow. It keeps the
shape of the original `ENGRAM` stack while moving qualification, deduplication, drafting,
approval, and verification into code.

This repository currently contains original scaffold code only. It does not vendor the upstream
`ENGRAM` implementation. If you later want to merge in upstream internals directly, verify the
upstream license state first.

## What is included

- a small in-memory backend for local development
- workflow schema models
- evaluation and duplicate-review logic
- draft generation and markdown rendering
- approval-gated commit and verification logic
- a Flask HTTP app with workflow endpoints
- a FastMCP server stub with workflow tools
- unit, API, and integration test stubs

## What is not included yet

- the full `ENGRAM` storage engine
- vector embeddings
- ChromaDB integration
- production UI behavior

## License

This scaffold is licensed under MIT. See `LICENSE`.

## Quick start

```bash
python -m venv venv
. venv/bin/activate
pip install -r requirements.txt
pytest
python webui.py
```

## Current endpoint surface

- `GET /api/search`
- `GET /api/chunk/<key>/<chunk_id>`
- `GET /api/memory/<key>`
- `POST /api/memory`
- `PUT /api/memory/<key>`
- `DELETE /api/memory/<key>`
- `POST /api/evaluate`
- `POST /api/draft`
- `POST /api/commit`
- `POST /api/verify`
- `GET /whoami`
- `GET /health`

## Current MCP surface

- `search_memories`
- `list_all_memories`
- `retrieve_chunk`
- `retrieve_memory`
- `store_memory`
- `delete_memory`
- `evaluate_candidate`
- `draft_memory`
- `commit_memory_with_approval`
- `verify_memory_commit`
