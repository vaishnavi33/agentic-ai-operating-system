"""MCP Kernel — central orchestrator of the AI operating system."""

from __future__ import annotations

import logging
from typing import Any

from kernel.context_manager import ContextManager
from kernel.execution_router import ExecutionRouter
from memory.long_term_memory import LongTermMemory
from memory.short_term_memory import ShortTermMemory
from models import ExecutionTrace, Process, ProcessState, Task

logger = logging.getLogger("ai_os.kernel")


class MCPKernel:
    """
    AI operating system kernel.

    Responsibilities:
    - execution context
    - process registry
    - tool routing
    - shared memory access
    - execution traces
    """

    def __init__(self) -> None:
        self.context_manager = ContextManager()
        self.router = ExecutionRouter()
        self.short_term = ShortTermMemory()
        self.long_term = LongTermMemory()
        self.process_registry: dict[str, Process] = {}
        self.traces: list[ExecutionTrace] = []
        self._active_task_id: str | None = None

    def boot(self) -> None:
        self.log("kernel_boot", "MCP Kernel initialized", {"tools": self.router.list_tools()})

    def register_task(self, task: Task) -> dict[str, Any]:
        self._active_task_id = task.id
        ctx = self.context_manager.register(task)
        self.short_term.save("active_task", task.model_dump(), task_id=task.id, tags=["task"])
        self.log("task_registered", f"Task registered: {task.id}", {"description": task.description})
        return ctx

    def register_process(self, process: Process) -> None:
        self.process_registry[process.id] = process
        self.log(
            "process_registered",
            f"Process {process.name} ({process.phase})",
            {"process_id": process.id, "state": process.state.value},
        )

    def update_process_state(self, process_id: str, state: ProcessState, output: dict[str, Any] | None = None) -> None:
        proc = self.process_registry.get(process_id)
        if not proc:
            return
        proc.state = state
        if output is not None:
            proc.output = output
        self.log("process_state_change", f"{proc.name} -> {state.value}", {"process_id": process_id})

    def invoke_tool(self, tool_name: str, **kwargs: Any) -> Any:
        self.log("tool_invoke", f"Invoking tool: {tool_name}", {"kwargs_keys": list(kwargs.keys())})
        result = self.router.invoke(tool_name, **kwargs)
        self.short_term.save(f"tool:{tool_name}", result, task_id=self._active_task_id, tags=["tool"])
        return result

    def broadcast(self, sender: str, message: dict[str, Any]) -> None:
        """Inter-agent message bus (in-process)."""
        self.short_term.save(
            f"msg:{sender}:{len(self.traces)}",
            message,
            task_id=self._active_task_id,
            tags=["inter_agent"],
        )
        self.log("agent_message", f"Message from {sender}", message)

    def log(self, event: str, message: str, data: dict[str, Any] | None = None) -> ExecutionTrace:
        trace = ExecutionTrace(event=event, component="kernel", message=message, data=data or {})
        self.traces.append(trace)
        logger.debug("%s: %s", event, message)
        return trace

    def get_active_processes(self) -> list[Process]:
        return [
            p for p in self.process_registry.values()
            if p.state in (ProcessState.PENDING, ProcessState.RUNNING, ProcessState.RETRYING)
        ]

    def snapshot(self) -> dict[str, Any]:
        return {
            "active_task": self._active_task_id,
            "process_count": len(self.process_registry),
            "trace_count": len(self.traces),
            "short_term_keys": self.short_term.list_keys(),
        }
