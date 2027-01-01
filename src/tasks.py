"""Calendar rules and validation, independent of the UI."""
from dataclasses import replace
from datetime import date, datetime, timedelta
from models import Task, TaskDraft

STATUSES = {"new": "New", "ongoing": "Ongoing", "done": "Done"}
PERIODS = ("Yesterday", "Today", "Tomorrow")


def local_now() -> str:
    return datetime.now().astimezone().isoformat()


def validate(draft: TaskDraft) -> dict[str, str]:
    errors = {}
    if not draft.title.strip():
        errors["title"] = "Give this task a title."
    elif len(draft.title.strip()) > 240:
        errors["title"] = "Keep the title under 240 characters."
    if not parse_tags(draft.tags):
        errors["tags"] = "Add at least one tag, separated by commas."
    if draft.period not in ("today", "tomorrow"):
        errors["period"] = "Choose Today or Tomorrow."
    if any(not item.title.strip() for item in draft.checklist):
        errors["checklist"] = "Give each checklist item a title, or remove it."
    return errors


def checklist_status(task: Task, today: date) -> Task:
    """Nonempty checklists complete tasks; incomplete ones reopen done tasks."""
    if not task.checklist:
        return task
    status = "done" if all(item.done for item in task.checklist) else (
        "ongoing" if task.status == "done" else task.status)
    if status == task.status:
        return task
    return replace(task, status=status, status_changed=local_now(),
        completed_on=today.isoformat() if status == "done" else None,
        scheduled=today.isoformat())


def parse_tags(raw: str) -> list[str]:
    return list(dict.fromkeys(t.strip().lstrip("#").strip() for t in raw.split(",") if t.strip().lstrip("#").strip()))


def draft_for(task: Task | None, today: date) -> TaskDraft:
    if not task:
        return TaskDraft()
    return TaskDraft(task.title, task.description, task.notes, ", ".join(task.tags),
                     "tomorrow" if task.scheduled > today.isoformat() else "today",
                     task.goal_id, list(task.checklist))


def period_for(task: Task, today: date) -> str:
    yesterday = (today - timedelta(days=1)).isoformat()
    if task.status == "done":
        if task.completed_on == yesterday:
            return "Yesterday"
        if task.completed_on == today.isoformat():
            return "Today"
        return "Archive"
    return "Tomorrow" if task.scheduled > today.isoformat() else "Today"


def roll_forward(task: Task, today: date) -> Task:
    if task.status != "done" and task.scheduled < today.isoformat():
        return replace(task, scheduled=today.isoformat())
    return task


def date_label(day: date) -> str:
    return f"{day:%a, %b} {day.day}"


def timestamp_label(value) -> str:
    if not value:
        return "—"
    dt = datetime.fromisoformat(value) if isinstance(value, str) else value
    dt = dt.astimezone()
    return f"{dt:%b} {dt.day}, {dt.year} · {dt:%H:%M}"


def matches(task: Task, query: str) -> bool:
    return query.strip().casefold() in " ".join([task.title, task.description, task.notes, *task.tags]).casefold()
