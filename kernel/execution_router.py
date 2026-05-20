"""Routes tool invocations and agent messages through the kernel."""

from __future__ import annotations

from typing import Any, Callable

from tools.search_tool import SearchTool
from tools.summarizer_tool import SummarizerTool
from tools.task_parser import TaskParser


class ExecutionRouter:
    """MCP-style tool router: maps tool names to handlers."""

    def __init__(self) -> None:
        self._task_parser = TaskParser()
        self._search = SearchTool()
        self._summarizer = SummarizerTool()
        self._handlers: dict[str, Callable[..., Any]] = {
            "parse_task": self._handle_parse,
            "search": self._handle_search,
            "summarize": self._handle_summarize,
        }

    def list_tools(self) -> list[str]:
        return list(self._handlers.keys())

    def invoke(self, tool_name: str, **kwargs: Any) -> Any:
        handler = self._handlers.get(tool_name)
        if handler is None:
            raise ValueError(f"Unknown tool: {tool_name}")
        return handler(**kwargs)

    def _handle_parse(self, description: str, **_: Any) -> dict[str, Any]:
        return self._task_parser.parse(description)

    def _handle_search(self, query: str, max_results: int = 5, **_: Any) -> list[dict[str, Any]]:
        return self._search.search(query, max_results=max_results)

    def _handle_summarize(self, findings: list[dict[str, Any]], focus: str = "key insights", **_: Any) -> dict[str, Any]:
        return self._summarizer.summarize(findings, focus=focus)
