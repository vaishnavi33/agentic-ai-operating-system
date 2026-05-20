"""Critic Agent — evaluates output quality and drives refinement."""

from __future__ import annotations

from typing import Any

from models import CriticEvaluation
from utils import clamp


class CriticAgent:
    """Scores worker outputs on completeness, reasoning, structure, and evidence."""

    PASS_THRESHOLD = 0.75

    def evaluate(self, artifact: dict[str, Any], *, phase: str = "summary") -> CriticEvaluation:
        issues: list[str] = []
        feedback: list[str] = []

        completeness = self._score_completeness(artifact, issues, feedback)
        reasoning = self._score_reasoning(artifact, issues, feedback)
        structure = self._score_structure(artifact, issues, feedback)
        evidence = self._score_evidence(artifact, issues, feedback)

        dimensions = {
            "completeness": completeness,
            "reasoning_quality": reasoning,
            "structure": structure,
            "evidence_quality": evidence,
        }

        score = clamp(
            completeness * 0.3 + reasoning * 0.25 + structure * 0.2 + evidence * 0.25
        )

        # Penalize very short summaries on first pass
        summary = artifact.get("summary", "")
        if phase == "summary" and len(summary) < 80:
            score = clamp(score - 0.15)
            issues.append("Summary too brief for executive audience")

        passed = score >= self.PASS_THRESHOLD and len(issues) <= 2

        return CriticEvaluation(
            score=round(score, 3),
            issues=issues,
            feedback=feedback,
            dimensions=dimensions,
            passed=passed,
        )

    def _score_completeness(self, artifact: dict[str, Any], issues: list[str], feedback: list[str]) -> float:
        score = 0.7
        if artifact.get("bullets"):
            score += 0.15
        else:
            issues.append("Missing bullet-point breakdown")
        if artifact.get("risks"):
            score += 0.1
        else:
            feedback.append("Add explicit risk section")
        return clamp(score)

    def _score_reasoning(self, artifact: dict[str, Any], issues: list[str], feedback: list[str]) -> float:
        comparison = artifact.get("comparison_notes", "")
        if comparison and "expand" in comparison.lower():
            issues.append("Weak comparative reasoning")
            return 0.55
        if artifact.get("themes"):
            return 0.85
        return 0.72

    def _score_structure(self, artifact: dict[str, Any], issues: list[str], feedback: list[str]) -> float:
        if artifact.get("summary") and (artifact.get("bullets") or artifact.get("risks")):
            return 0.9
        feedback.append("Improve section structure: summary + bullets + risks")
        return 0.6

    def _score_evidence(self, artifact: dict[str, Any], issues: list[str], feedback: list[str]) -> float:
        sources = artifact.get("sources", [])
        if len(sources) >= 2:
            return 0.88
        if len(sources) == 1:
            feedback.append("Cite additional sources for stronger evidence")
            return 0.7
        issues.append("No sources cited")
        return 0.5
