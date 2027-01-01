"""Immutable task records and form drafts."""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class ChecklistItem:
    title: str
    done: bool = False


@dataclass(frozen=True)
class Goal:
    id: str
    title: str
    description: str = ""


@dataclass(frozen=True)
class GoalDraft:
    title: str = ""
    description: str = ""
    tasks: str = ""


@dataclass(frozen=True)
class StatusEvent:
    status: str
    at: str
    reason: str = "manual"


@dataclass(frozen=True)
class TaskTiming:
    seconds: dict[str, float]
    known: list[str]
    lead_seconds: float | None
    reopens: int
    complete: bool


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
    goal_id: str | None = None
    checklist: list[ChecklistItem] = field(default_factory=list)
    status_history: list[StatusEvent] = field(default_factory=list)
    history_complete: bool = False
    priority_order: int = 0


@dataclass(frozen=True)
class TaskDraft:
    title: str = ""
    description: str = ""
    notes: str = ""
    tags: str = "personal"
    period: str = "today"
    goal_id: str | None = None
    checklist: list[ChecklistItem] = field(default_factory=list)


@dataclass(frozen=True)
class AppSettings:
    theme_mode: str = "light"
    language: str = "en"
    default_period: str = "today"
    show_completed_today: bool = True
    focus_minutes: int = 25
    short_break_minutes: int = 5
    long_break_minutes: int = 15
