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


@dataclass(frozen=True)
class AppSettings:
    theme_mode: str = "light"
    default_period: str = "today"
    show_completed_today: bool = True
    focus_minutes: int = 25
    short_break_minutes: int = 5
    long_break_minutes: int = 15
