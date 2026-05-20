"""Validator Agent — final consistency and structure checks."""

from __future__ import annotations

from typing import Any

from models import FinalOutput, ValidationResult


class ValidatorAgent:
    """Validates final output before release to the user."""

    REQUIRED_SECTIONS = ["summary", "risks", "bullets"]

    def validate(self, artifact: dict[str, Any], critic_score: float) -> ValidationResult:
        issues: list[str] = []
        present: list[str] = []

        for section in self.REQUIRED_SECTIONS:
            if artifact.get(section):
                present.append(section)
            else:
                issues.append(f"Missing required section: {section}")

        if critic_score < 0.6:
            issues.append("Critic score below minimum acceptance threshold")

        if artifact.get("summary") and len(str(artifact["summary"])) < 40:
            issues.append("Summary fails minimum length requirement")

        passed = len(issues) == 0

        return ValidationResult(
            passed=passed,
            issues=issues,
            sections_present=present,
        )

    def finalize(
        self,
        artifact: dict[str, Any],
        *,
        execution_steps: list[str],
        memory_keys: list[str],
        critic_score: float,
    ) -> FinalOutput:
        confidence = min(0.98, 0.7 + critic_score * 0.3)

        return FinalOutput(
            summary=str(artifact.get("summary", "")),
            confidence=round(confidence, 2),
            execution_steps=execution_steps,
            memory_used=memory_keys,
            critic_score=critic_score,
            details={
                "bullets": artifact.get("bullets", []),
                "risks": artifact.get("risks", []),
                "sources": artifact.get("sources", []),
            },
        )
