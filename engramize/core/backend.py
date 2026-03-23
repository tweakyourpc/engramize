"""
Backend abstraction plus an in-memory implementation for the scaffold.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Protocol
import re


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _tokenize(text: str) -> set[str]:
    return {token for token in re.findall(r"[a-z0-9]+", text.lower()) if len(token) > 1}


def _chunk_text(text: str, max_chars: int = 800) -> list[str]:
    paragraphs = [part.strip() for part in text.split("\n\n") if part.strip()]
    if not paragraphs:
        return [text.strip()] if text.strip() else []

    chunks: list[str] = []
    current = ""
    for paragraph in paragraphs:
        candidate = f"{current}\n\n{paragraph}".strip() if current else paragraph
        if len(candidate) <= max_chars:
            current = candidate
            continue
        if current:
            chunks.append(current)
        current = paragraph
        while len(current) > max_chars:
            chunks.append(current[:max_chars].rstrip())
            current = current[max_chars:].lstrip()
    if current:
        chunks.append(current)
    return chunks


@dataclass(slots=True)
class SearchHit:
    key: str
    chunk_id: int
    title: str
    score: float
    snippet: str
    tags: list[str]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(slots=True)
class RetrievedChunk:
    key: str
    chunk_id: int
    text: str
    title: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(slots=True)
class StoredMemory:
    key: str
    title: str
    tags: list[str]
    content: str
    created_at: str
    updated_at: str
    chars: int
    lines: int
    chunk_count: int
    chunks: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


class MemoryBackend(Protocol):
    def search_memories(self, query: str, limit: int = 5) -> list[SearchHit]:
        ...

    def retrieve_chunk(self, key: str, chunk_id: int) -> RetrievedChunk | None:
        ...

    def retrieve_memory(self, key: str) -> StoredMemory | None:
        ...

    def store_memory(self, key: str, content: str, tags: list[str], title: str | None = None) -> StoredMemory:
        ...

    def delete_memory(self, key: str) -> bool:
        ...

    def list_memories(self) -> list[StoredMemory]:
        ...

    def stats(self) -> dict[str, object]:
        ...


class InMemoryMemoryBackend:
    def __init__(self) -> None:
        self._memories: dict[str, StoredMemory] = {}

    def search_memories(self, query: str, limit: int = 5) -> list[SearchHit]:
        query_terms = _tokenize(query)
        if not query_terms:
            return []

        hits: list[SearchHit] = []
        for memory in self._memories.values():
            for chunk_id, chunk in enumerate(memory.chunks):
                haystack = " ".join([memory.title, chunk, " ".join(memory.tags)])
                chunk_terms = _tokenize(haystack)
                overlap = len(query_terms & chunk_terms)
                if overlap == 0:
                    continue
                score = round(overlap / max(len(query_terms), 1), 3)
                hits.append(
                    SearchHit(
                        key=memory.key,
                        chunk_id=chunk_id,
                        title=memory.title,
                        score=score,
                        snippet=chunk[:150] + ("..." if len(chunk) > 150 else ""),
                        tags=list(memory.tags),
                    )
                )

        hits.sort(key=lambda item: item.score, reverse=True)
        return hits[:limit]

    def retrieve_chunk(self, key: str, chunk_id: int) -> RetrievedChunk | None:
        memory = self._memories.get(key)
        if memory is None:
            return None
        if chunk_id < 0 or chunk_id >= len(memory.chunks):
            return None
        return RetrievedChunk(key=key, chunk_id=chunk_id, text=memory.chunks[chunk_id], title=memory.title)

    def retrieve_memory(self, key: str) -> StoredMemory | None:
        return self._memories.get(key)

    def store_memory(self, key: str, content: str, tags: list[str], title: str | None = None) -> StoredMemory:
        existing = self._memories.get(key)
        now = _now()
        created_at = existing.created_at if existing else now
        resolved_title = title or (existing.title if existing else key)
        chunks = _chunk_text(content)

        memory = StoredMemory(
            key=key,
            title=resolved_title,
            tags=list(tags),
            content=content,
            created_at=created_at,
            updated_at=now,
            chars=len(content),
            lines=len(content.splitlines()),
            chunk_count=len(chunks),
            chunks=chunks,
        )
        self._memories[key] = memory
        return memory

    def delete_memory(self, key: str) -> bool:
        return self._memories.pop(key, None) is not None

    def list_memories(self) -> list[StoredMemory]:
        return sorted(self._memories.values(), key=lambda memory: memory.updated_at, reverse=True)

    def stats(self) -> dict[str, object]:
        total_chunks = sum(memory.chunk_count for memory in self._memories.values())
        return {
            "total_memories": len(self._memories),
            "total_chunks": total_chunks,
            "backend": "in-memory",
        }
