"""Typed public import specifications and durable idempotency receipts."""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class AgentGoal:
    key: str
    title: str
    description: str = ""


@dataclass(frozen=True)
class AgentTask:
    key: str
    title: str
    description: str = ""
    notes: str = ""
    tags: list[str] = field(default_factory=lambda: ["personal"])
    period: str = "today"
    goal_key: str | None = None
    goal_id: str | None = None
    checklist: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class AgentBundle:
    import_id: str
    source: str
    digest: str
    goals: list[AgentGoal]
    tasks: list[AgentTask]


@dataclass(frozen=True)
class AgentReceipt:
    id: str
    import_id: str
    source: str
    digest: str
    goals: dict[str, str] = field(default_factory=dict)
    tasks: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class AgentDraft:
    text: str = ""
