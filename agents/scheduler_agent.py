"""Scheduler Agent — prioritizes tasks and defines execution order."""

from __future__ import annotations

from models import ExecutionSchedule, Task, TaskPriority


class SchedulerAgent:
    """Produces an execution schedule from a parsed task."""

    DEFAULT_PIPELINE = ["research", "analyze", "summarize", "critique", "validate"]

    PARALLELIZABLE = {
        "research": ["entity_research"],
    }

    def schedule(self, task: Task) -> ExecutionSchedule:
        parse_meta = task.metadata.get("parse", {})
        suggested = parse_meta.get("suggested_phases", self.DEFAULT_PIPELINE)

        # Normalize: always include core worker pipeline, then system phases
        core = ["research", "analyze", "summarize"]
        phases = [p for p in core if p in suggested or p in core]
        if "critique" not in phases:
            phases.append("critique")
        if "validate" not in phases:
            phases.append("validate")

        parallel_groups: list[list[str]] = []
        entities = parse_meta.get("entities", [])
        companies = [e["value"] for e in entities if e.get("type") == "company"]
        if len(companies) > 1 and "research" in phases:
            parallel_groups.append([f"research_{c.lower()}" for c in companies])

        return ExecutionSchedule(
            phases=phases,
            parallel_groups=parallel_groups,
            priority=task.priority,
        )

    def prioritize(self, tasks: list[Task]) -> list[Task]:
        order = {
            TaskPriority.CRITICAL: 0,
            TaskPriority.HIGH: 1,
            TaskPriority.NORMAL: 2,
            TaskPriority.LOW: 3,
        }
        return sorted(tasks, key=lambda t: order.get(t.priority, 2))
