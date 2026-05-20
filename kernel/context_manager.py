"""Execution context registration and lifecycle."""

from __future__ import annotations

from typing import Any

from models import Task


class ContextManager:
    """Maintains per-task execution context for the kernel."""

    def __init__(self) -> None:
        self._contexts: dict[str, dict[str, Any]] = {}

    def register(self, task: Task) -> dict[str, Any]:
        ctx = {
            "task_id": task.id,
            "description": task.description,
            "priority": task.priority.value,
            "metadata": task.metadata,
            "variables": {},
            "artifacts": {},
        }
        self._contexts[task.id] = ctx
        return ctx

    def get(self, task_id: str) -> dict[str, Any] | None:
        return self._contexts.get(task_id)

    def set_variable(self, task_id: str, key: str, value: Any) -> None:
        ctx = self._contexts.setdefault(task_id, {})
        ctx.setdefault("variables", {})[key] = value

    def get_variable(self, task_id: str, key: str, default: Any = None) -> Any:
        ctx = self._contexts.get(task_id, {})
        return ctx.get("variables", {}).get(key, default)

    def set_artifact(self, task_id: str, key: str, value: Any) -> None:
        ctx = self._contexts.setdefault(task_id, {})
        ctx.setdefault("artifacts", {})[key] = value

    def get_artifact(self, task_id: str, key: str, default: Any = None) -> Any:
        ctx = self._contexts.get(task_id, {})
        return ctx.get("artifacts", {}).get(key, default)

    def clear(self, task_id: str) -> None:
        self._contexts.pop(task_id, None)
