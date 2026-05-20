"""Process Manager Agent — splits tasks into sub-processes with dependencies."""

from __future__ import annotations

from models import ExecutionSchedule, Process, ProcessState, Task


class ProcessManagerAgent:
    """Creates and tracks sub-processes for task execution."""

    def create_processes(self, task: Task, schedule: ExecutionSchedule) -> list[Process]:
        processes: list[Process] = []
        parse_meta = task.metadata.get("parse", {})
        entities = parse_meta.get("entities", [])
        companies = [e["value"] for e in entities if e.get("type") == "company"]

        prev_ids: list[str] = []

        # Research sub-processes per entity or single research step
        if "research" in schedule.phases:
            if companies:
                research_ids: list[str] = []
                for company in companies:
                    proc = Process(
                        task_id=task.id,
                        name=f"Research {company}",
                        phase="research",
                        dependencies=list(prev_ids),
                    )
                    processes.append(proc)
                    research_ids.append(proc.id)
                prev_ids = research_ids
            else:
                proc = Process(
                    task_id=task.id,
                    name="Research topic",
                    phase="research",
                    dependencies=[],
                )
                processes.append(proc)
                prev_ids = [proc.id]

        if "analyze" in schedule.phases:
            analyze = Process(
                task_id=task.id,
                name="Analyze findings",
                phase="analyze",
                dependencies=list(prev_ids),
            )
            processes.append(analyze)
            prev_ids = [analyze.id]

        if "summarize" in schedule.phases:
            summary = Process(
                task_id=task.id,
                name="Summarize results",
                phase="summarize",
                dependencies=list(prev_ids),
            )
            processes.append(summary)
            prev_ids = [summary.id]

        # System phases (no worker execution)
        for phase in ("critique", "validate"):
            if phase in schedule.phases:
                proc = Process(
                    task_id=task.id,
                    name=f"System {phase}",
                    phase=phase,
                    dependencies=list(prev_ids),
                    state=ProcessState.PENDING,
                )
                processes.append(proc)
                prev_ids = [proc.id]

        return processes

    def get_ready_processes(self, processes: list[Process]) -> list[Process]:
        """Return processes whose dependencies are satisfied."""
        completed = {p.id for p in processes if p.state == ProcessState.COMPLETED}
        ready: list[Process] = []
        for proc in processes:
            if proc.state != ProcessState.PENDING:
                continue
            if proc.phase in ("critique", "validate"):
                continue
            if all(dep in completed for dep in proc.dependencies):
                ready.append(proc)
        return ready

    def mark_retry(self, process: Process) -> bool:
        """Increment retry count; return False if max retries exceeded."""
        if process.retry_count >= process.max_retries:
            process.state = ProcessState.FAILED
            return False
        process.retry_count += 1
        process.state = ProcessState.RETRYING
        return True
