"""Memory Manager Agent — central memory API for workers and kernel."""

from __future__ import annotations

from typing import Any

from kernel.mcp_kernel import MCPKernel
from models import MemoryRecord, Task


class MemoryManagerAgent:
    """Coordinates short-term and long-term memory access."""

    def __init__(self, kernel: MCPKernel) -> None:
        self.kernel = kernel

    def load_context(self, task: Task) -> dict[str, Any]:
        """Load execution context including prior long-term knowledge."""
        ctx = self.kernel.context_manager.get(task.id) or {}
        similar = self.kernel.long_term.find_similar(task.description)
        prior = [{"key": r.key, "preview": str(r.value)[:120]} for r in similar]

        self.save_memory(
            f"context:{task.id}",
            {"task": task.description, "prior_knowledge": prior},
            scope="short_term",
            task_id=task.id,
            tags=["context"],
        )

        return {
            "task_id": task.id,
            "description": task.description,
            "prior_knowledge_count": len(prior),
            "prior_knowledge": prior,
            "short_term_keys": self.kernel.short_term.list_keys(),
        }

    def save_memory(
        self,
        key: str,
        value: Any,
        *,
        scope: str = "short_term",
        task_id: str | None = None,
        tags: list[str] | None = None,
    ) -> MemoryRecord:
        if scope == "long_term":
            return self.kernel.long_term.save(key, value, task_id=task_id, tags=tags)
        return self.kernel.short_term.save(key, value, task_id=task_id, tags=tags)

    def retrieve_memory(self, key: str, scope: str = "short_term", default: Any = None) -> Any:
        if scope == "long_term":
            return self.kernel.long_term.retrieve(key, default)
        return self.kernel.short_term.retrieve(key, default)

    def clear_memory(self, scope: str = "short_term") -> None:
        if scope == "long_term":
            self.kernel.long_term.clear()
        else:
            self.kernel.short_term.clear()

    def persist_task_completion(self, task_id: str, summary: str, metadata: dict[str, Any]) -> None:
        self.save_memory(
            f"completed:{task_id}",
            {"summary": summary, **metadata},
            scope="long_term",
            task_id=task_id,
            tags=["completed", "summary"],
        )
