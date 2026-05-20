"""Long-term memory: completed tasks and reusable knowledge."""

from __future__ import annotations

from typing import Any

from models import MemoryRecord


class LongTermMemory:
    """Persistent knowledge store (in-process for MVP)."""

    def __init__(self) -> None:
        self._store: dict[str, MemoryRecord] = {}
        self._task_index: dict[str, list[str]] = {}

    def save(self, key: str, value: Any, *, task_id: str | None = None, tags: list[str] | None = None) -> MemoryRecord:
        record = MemoryRecord(
            key=key,
            value=value,
            scope="long_term",
            tags=tags or [],
            task_id=task_id,
        )
        self._store[key] = record
        if task_id:
            self._task_index.setdefault(task_id, []).append(key)
        return record

    def retrieve(self, key: str, default: Any = None) -> Any:
        record = self._store.get(key)
        return record.value if record else default

    def retrieve_by_task(self, task_id: str) -> list[MemoryRecord]:
        keys = self._task_index.get(task_id, [])
        return [self._store[k] for k in keys if k in self._store]

    def list_keys(self) -> list[str]:
        return list(self._store.keys())

    def clear(self) -> None:
        self._store.clear()
        self._task_index.clear()

    def find_similar(self, query: str, limit: int = 3) -> list[MemoryRecord]:
        """Simple keyword overlap search for reusable context."""
        query_tokens = set(query.lower().split())
        scored: list[tuple[int, MemoryRecord]] = []
        for record in self._store.values():
            text = str(record.value).lower()
            overlap = len(query_tokens & set(text.split()))
            if overlap > 0:
                scored.append((overlap, record))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [r for _, r in scored[:limit]]
