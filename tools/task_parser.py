"""Parse user tasks into structured intent and entities."""

from __future__ import annotations

import re
from typing import Any

from models import Task, TaskPriority


class TaskParser:
    """Extract intent, entities, and suggested phases from natural language tasks."""

    PHASE_KEYWORDS: dict[str, list[str]] = {
        "research": ["research", "find", "investigate", "look up", "explore"],
        "analyze": ["analyze", "analysis", "compare", "evaluate", "assess"],
        "summarize": ["summarize", "summary", "report", "brief"],
        "critique": ["critique", "review", "critically"],
        "validate": ["validate", "verify", "confirm"],
    }

    ENTITY_PATTERNS = [
        (r"\b(NVIDIA|AMD|Intel|Google|Microsoft|OpenAI|Meta)\b", "company"),
        (r"\b(earnings|revenue|market|risk|AI|chips?)\b", "topic"),
    ]

    PRIORITY_KEYWORDS: dict[str, TaskPriority] = {
        "urgent": TaskPriority.CRITICAL,
        "asap": TaskPriority.CRITICAL,
        "important": TaskPriority.HIGH,
    }

    def parse(self, description: str) -> dict[str, Any]:
        """Return structured parse result for a task description."""
        lower = description.lower()
        intent = self._detect_intent(lower)
        entities = self._extract_entities(description)
        phases = self._suggest_phases(lower)
        priority = self._detect_priority(lower)

        return {
            "description": description,
            "intent": intent,
            "entities": entities,
            "suggested_phases": phases,
            "priority": priority,
            "keywords": list(set(re.findall(r"\b[a-z]{4,}\b", lower))),
        }

    def create_task(self, description: str) -> Task:
        parsed = self.parse(description)
        return Task(
            description=description,
            priority=parsed["priority"],
            metadata={"parse": parsed},
        )

    def _detect_intent(self, text: str) -> str:
        if any(w in text for w in ["research", "investigate", "find"]):
            return "research_and_report"
        if any(w in text for w in ["analyze", "compare", "evaluate"]):
            return "analysis"
        if any(w in text for w in ["summarize", "summary"]):
            return "summarization"
        return "general_execution"

    def _extract_entities(self, text: str) -> list[dict[str, str]]:
        entities: list[dict[str, str]] = []
        for pattern, kind in self.ENTITY_PATTERNS:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                entities.append({"value": match.group(1), "type": kind})
        return entities

    def _suggest_phases(self, text: str) -> list[str]:
        phases: list[str] = []
        for phase, keywords in self.PHASE_KEYWORDS.items():
            if any(kw in text for kw in keywords):
                phases.append(phase)
        if not phases:
            phases = ["research", "analyze", "summarize"]
        if "critique" not in phases:
            phases.append("critique")
        if "validate" not in phases:
            phases.append("validate")
        return phases

    def _detect_priority(self, text: str) -> TaskPriority:
        for keyword, priority in self.PRIORITY_KEYWORDS.items():
            if keyword in text:
                return priority
        return TaskPriority.NORMAL
