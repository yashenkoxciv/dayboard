"""Immutable task records and form drafts."""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Task:
    id: str
    title: str
    description: str = ""
    notes: str = ""
    tags: list[str] = field(default_factory=list)
    status: str = "new"
    scheduled: str = ""
    status_changed: str = ""
    completed_on: str | None = None


@dataclass(frozen=True)
class TaskDraft:
    title: str = ""
    description: str = ""
    notes: str = ""
    tags: str = "personal"
    period: str = "today"
