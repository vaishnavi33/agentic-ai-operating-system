"""Core domain models for the Agentic AI Operating System."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _new_id() -> str:
    return str(uuid4())


class ProcessState(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRYING = "retrying"


class TaskPriority(str, Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


class Task(BaseModel):
    """User-submitted unit of work."""

    id: str = Field(default_factory=_new_id)
    description: str
    priority: TaskPriority = TaskPriority.NORMAL
    metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=_utc_now)


class Process(BaseModel):
    """A schedulable sub-process derived from a task."""

    id: str = Field(default_factory=_new_id)
    task_id: str
    name: str
    phase: str
    state: ProcessState = ProcessState.PENDING
    dependencies: list[str] = Field(default_factory=list)
    retry_count: int = 0
    max_retries: int = 2
    output: dict[str, Any] | None = None
    error: str | None = None


class AgentOutput(BaseModel):
    """Structured output from a worker or system agent."""

    agent_name: str
    process_id: str | None = None
    phase: str
    content: dict[str, Any]
    confidence: float = Field(ge=0.0, le=1.0, default=0.8)
    timestamp: datetime = Field(default_factory=_utc_now)


class CriticEvaluation(BaseModel):
    """Quality assessment from the critic agent."""

    score: float = Field(ge=0.0, le=1.0)
    issues: list[str] = Field(default_factory=list)
    feedback: list[str] = Field(default_factory=list)
    dimensions: dict[str, float] = Field(default_factory=dict)
    passed: bool = False


class MemoryRecord(BaseModel):
    """Entry in short-term or long-term memory."""

    key: str
    value: Any
    scope: str = "short_term"
    tags: list[str] = Field(default_factory=list)
    task_id: str | None = None
    created_at: datetime = Field(default_factory=_utc_now)


class ExecutionTrace(BaseModel):
    """Single event in the kernel execution log."""

    event: str
    component: str
    message: str
    data: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=_utc_now)


class ExecutionSchedule(BaseModel):
    """Ordered phases produced by the scheduler."""

    phases: list[str]
    parallel_groups: list[list[str]] = Field(default_factory=list)
    priority: TaskPriority = TaskPriority.NORMAL


class ValidationResult(BaseModel):
    """Final validation outcome."""

    passed: bool
    issues: list[str] = Field(default_factory=list)
    sections_present: list[str] = Field(default_factory=list)


class FinalOutput(BaseModel):
    """Validated system response."""

    summary: str
    confidence: float
    execution_steps: list[str]
    memory_used: list[str]
    critic_score: float
    details: dict[str, Any] = Field(default_factory=dict)
