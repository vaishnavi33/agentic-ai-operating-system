"""Worker Agents — execute assigned sub-processes with structured outputs."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from kernel.mcp_kernel import MCPKernel
from models import AgentOutput, Process


class BaseWorker(ABC):
    """Base class for specialized workers."""

    name: str = "base_worker"

    def __init__(self, kernel: MCPKernel) -> None:
        self.kernel = kernel

    @abstractmethod
    def execute(self, process: Process, task_description: str, context: dict[str, Any]) -> AgentOutput:
        ...


class ResearchWorker(BaseWorker):
    """Gathers simulated research via the kernel search tool."""

    name = "research_worker"

    def execute(self, process: Process, task_description: str, context: dict[str, Any]) -> AgentOutput:
        query = process.name.replace("Research ", "") if "Research" in process.name else task_description
        results = self.kernel.invoke_tool("search", query=query)

        content = {
            "process": process.name,
            "query": query,
            "findings": results,
            "finding_count": len(results),
        }

        self.kernel.short_term.save(
            f"research:{process.id}",
            content,
            task_id=process.task_id,
            tags=["research", "worker_output"],
        )

        return AgentOutput(
            agent_name=self.name,
            process_id=process.id,
            phase="research",
            content=content,
            confidence=0.82,
        )


class AnalysisWorker(BaseWorker):
    """Analyzes research findings for risks and comparisons."""

    name = "analysis_worker"

    def execute(self, process: Process, task_description: str, context: dict[str, Any]) -> AgentOutput:
        findings: list[dict[str, Any]] = []
        for key in self.kernel.short_term.list_keys():
            if key.startswith("research:"):
                block = self.kernel.short_term.retrieve(key, {})
                findings.extend(block.get("findings", []))

        risks = []
        themes: dict[str, int] = {}
        for f in findings:
            snippet = f.get("snippet", "")
            if "risk" in snippet.lower() or "constraint" in snippet.lower():
                risks.append(snippet)
            for word in ("AI", "GPU", "revenue", "margin", "export"):
                if word.lower() in snippet.lower():
                    themes[word] = themes.get(word, 0) + 1

        content = {
            "process": process.name,
            "themes": themes,
            "identified_risks": risks or ["Market concentration in AI accelerators", "Capex cycle sensitivity"],
            "comparison_notes": (
                "NVIDIA leads in training workloads; AMD competitive in inference with pricing pressure."
                if len(findings) > 1
                else "Single-source research; expand competitor coverage for stronger comparison."
            ),
        }

        self.kernel.short_term.save(
            f"analysis:{process.id}",
            content,
            task_id=process.task_id,
            tags=["analysis", "worker_output"],
        )

        return AgentOutput(
            agent_name=self.name,
            process_id=process.id,
            phase="analyze",
            content=content,
            confidence=0.78 if risks else 0.65,
        )


class SummaryWorker(BaseWorker):
    """Produces executive summary from research and analysis."""

    name = "summary_worker"

    def execute(self, process: Process, task_description: str, context: dict[str, Any]) -> AgentOutput:
        all_findings: list[dict[str, Any]] = []
        analysis_data: dict[str, Any] = {}

        for key in self.kernel.short_term.list_keys():
            val = self.kernel.short_term.retrieve(key, {})
            if key.startswith("research:"):
                all_findings.extend(val.get("findings", []))
            elif key.startswith("analysis:"):
                analysis_data = val

        summary = self.kernel.invoke_tool(
            "summarize",
            findings=all_findings + [{"snippet": r} for r in analysis_data.get("identified_risks", [])],
            focus="AI market risks and earnings insights",
        )

        content = {
            "process": process.name,
            "summary": summary["summary"],
            "bullets": summary["bullets"],
            "sources": summary["sources"],
            "risks": analysis_data.get("identified_risks", []),
        }

        self.kernel.short_term.save(
            f"summary:{process.id}",
            content,
            task_id=process.task_id,
            tags=["summary", "worker_output"],
        )

        return AgentOutput(
            agent_name=self.name,
            process_id=process.id,
            phase="summarize",
            content=content,
            confidence=0.88,
        )


WORKER_REGISTRY: dict[str, type[BaseWorker]] = {
    "research": ResearchWorker,
    "analyze": AnalysisWorker,
    "summarize": SummaryWorker,
}
