"""Summarization tool for consolidating worker outputs."""

from __future__ import annotations

from typing import Any


class SummarizerTool:
    """Produce structured summaries from research and analysis artifacts."""

    def summarize(
        self,
        findings: list[dict[str, Any]],
        *,
        focus: str = "key risks and insights",
        max_bullets: int = 6,
    ) -> dict[str, Any]:
        bullets: list[str] = []
        sources: list[str] = []

        for item in findings:
            if isinstance(item, dict):
                snippet = item.get("snippet") or item.get("summary") or str(item)
                source = item.get("source", "unknown")
                bullets.append(snippet.strip())
                if source not in sources:
                    sources.append(source)

        bullets = bullets[:max_bullets]
        summary_text = (
            f"Executive summary ({focus}): "
            + " ".join(bullets[:3])
            + (" Additional points noted in structured output." if len(bullets) > 3 else "")
        )

        return {
            "summary": summary_text,
            "bullets": bullets,
            "sources": sources,
            "focus": focus,
        }
