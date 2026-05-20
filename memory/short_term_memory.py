"""Short-term memory: active execution context and intermediate outputs."""

from __future__ import annotations

from typing import Any

from models import MemoryRecord


class ShortTermMemory:
    """In-memory store for the current execution session."""

    def __init__(self) -> None:
        self._store: dict[str, MemoryRecord] = {}

    def save(self, key: str, value: Any, *, task_id: str | None = None, tags: list[str] | None = None) -> MemoryRecord:
        record = MemoryRecord(
            key=key,
            value=value,
            scope="short_term",
            tags=tags or [],
            task_id=task_id,
        )
        self._store[key] = record
        return record

    def retrieve(self, key: str, default: Any = None) -> Any:
        record = self._store.get(key)
        return record.value if record else default

    def retrieve_record(self, key: str) -> MemoryRecord | None:
        return self._store.get(key)

    def list_keys(self) -> list[str]:
        return list(self._store.keys())

    def search_by_tag(self, tag: str) -> list[MemoryRecord]:
        return [r for r in self._store.values() if tag in r.tags]

    def clear(self) -> None:
        self._store.clear()

    def snapshot(self) -> dict[str, Any]:
        return {k: r.value for k, r in self._store.items()}
