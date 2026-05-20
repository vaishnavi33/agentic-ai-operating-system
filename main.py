"""Entry point for the Agentic AI Operating System."""

from __future__ import annotations

import sys
from pathlib import Path

from agents.orchestrator_agent import OrchestratorAgent
from kernel.mcp_kernel import MCPKernel
from tools.task_parser import TaskParser
from utils import setup_logging

TASKS_FILE = Path(__file__).parent / "tasks" / "sample_tasks.txt"


def load_sample_tasks(path: Path = TASKS_FILE) -> list[str]:
    """Load non-empty, non-comment lines from the tasks file."""
    if not path.exists():
        return [
            "Research NVIDIA earnings and summarize key AI market risks.",
        ]
    tasks: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            tasks.append(line)
    return tasks


def main() -> int:
    """Initialize kernel, run orchestration pipeline, print traces and final output."""
    logger = setup_logging()
    logger.info("Starting Agentic AI Operating System")

    tasks = load_sample_tasks()
    if len(sys.argv) > 1:
        tasks = [" ".join(sys.argv[1:])]

    kernel = MCPKernel()
    orchestrator = OrchestratorAgent(kernel=kernel)
    parser = TaskParser()

    print("\n" + "=" * 50)
    print("  AGENTIC AI OPERATING SYSTEM")
    print("  Multi-Agent Orchestration Framework")
    print("=" * 50)
    print(f"\nLoaded {len(tasks)} task(s)\n")

    results = []
    for i, description in enumerate(tasks, start=1):
        print(f"\n>>> Running Task {i}/{len(tasks)}")
        parsed = parser.parse(description)
        print(f"    Intent: {parsed['intent']}")
        print(f"    Entities: {[e['value'] for e in parsed['entities']]}")

        final = orchestrator.run_task(description)
        results.append(final)

    print("\n" + "=" * 50)
    print("  ALL TASKS COMPLETE")
    print("=" * 50)
    for i, result in enumerate(results, start=1):
        print(f"\nTask {i} confidence: {result.confidence} | critic: {result.critic_score}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
