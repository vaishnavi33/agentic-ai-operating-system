"""Simulated search tool for research workers."""

from __future__ import annotations

from typing import Any


class SearchTool:
    """Mock search returning structured snippets (no external API)."""

    KNOWLEDGE_BASE: dict[str, list[dict[str, str]]] = {
        "nvidia": [
            {
                "title": "NVIDIA Q4 Earnings Highlights",
                "snippet": "Data center revenue grew 409% YoY driven by AI GPU demand (H100/H200).",
                "source": "simulated_earnings_report",
            },
            {
                "title": "AI Market Exposure",
                "snippet": "NVIDIA faces concentration risk in hyperscaler capex cycles and export controls.",
                "source": "simulated_market_analysis",
            },
        ],
        "amd": [
            {
                "title": "AMD MI300 Ramp",
                "snippet": "AMD gaining share in inference workloads; margin pressure vs NVIDIA.",
                "source": "simulated_competitor_brief",
            },
        ],
        "ai": [
            {
                "title": "AI Chip Market Risks",
                "snippet": "Supply constraints, geopolitical restrictions, and model efficiency gains threaten hardware TAM.",
                "source": "simulated_risk_memo",
            },
        ],
        "earnings": [
            {
                "title": "Semiconductor Earnings Cycle",
                "snippet": "Elevated valuations tied to AI narrative; sensitivity to capex guidance revisions.",
                "source": "simulated_sector_note",
            },
        ],
    }

    def search(self, query: str, max_results: int = 5) -> list[dict[str, Any]]:
        """Return mock search results relevant to query tokens."""
        tokens = query.lower().split()
        results: list[dict[str, Any]] = []
        seen: set[str] = set()

        for token in tokens:
            for key, entries in self.KNOWLEDGE_BASE.items():
                if key in token or token in key:
                    for entry in entries:
                        uid = entry["title"]
                        if uid not in seen:
                            seen.add(uid)
                            results.append({**entry, "relevance": 0.85})

        if not results:
            results.append({
                "title": f"General result for: {query}",
                "snippet": f"Simulated findings related to '{query}' in the AI semiconductor space.",
                "source": "simulated_fallback",
                "relevance": 0.6,
            })

        return results[:max_results]
