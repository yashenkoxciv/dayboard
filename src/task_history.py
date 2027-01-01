"""Status transitions and elapsed calendar-time accounting, independent of UI."""
from dataclasses import replace
from datetime import date, datetime, timezone
from models import StatusEvent, Task, TaskTiming

STATUSES = ("new", "ongoing", "done")


def parse_time(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value) if isinstance(value, str) else value
        return dt.astimezone(timezone.utc)
    except (ValueError, TypeError, AttributeError, OverflowError):
        return None


def history_for(task: Task) -> list[StatusEvent]:
    """An old task only tells us when it entered its current status."""
    if task.status_history:
        return list(task.status_history)
    if parse_time(task.status_changed):
        return [StatusEvent(task.status, task.status_changed, "legacy")]
    return []


def transition(task: Task, status: str, today: date, reason="manual", at=None) -> Task:
    if status not in STATUSES:
        raise ValueError("Unknown task status.")
    if task.status == status:
        return task
    at = at or datetime.now().astimezone().isoformat()
    events = history_for(task)
    return replace(task, status=status, status_changed=at,
        completed_on=today.isoformat() if status == "done" else None,
        scheduled=today.isoformat(),
        status_history=[*events, StatusEvent(status, at, reason)])


def task_timing(task: Task, created=None, now=None) -> TaskTiming:
    now = parse_time(now) or datetime.now(timezone.utc)
    events = [(event, parse_time(event.at)) for event in history_for(task)]
    events = [(event, at) for event, at in events if at is not None and event.status in STATUSES]
    # Final Done isn't continuing work. Its time only counts if later reopened.
    end = min(now, events[-1][1]) if events and task.status == "done" else now
    seconds = dict.fromkeys(STATUSES, 0.0)
    known = set(STATUSES) if task.history_complete else set()
    for i, (event, start) in enumerate(events):
        stop = min(end, events[i + 1][1]) if i + 1 < len(events) else end
        if stop > start:
            seconds[event.status] += (stop - start).total_seconds()
        if start <= end:
            known.add(event.status)
    # New tasks record creation before the database assigns its metadata timestamp.
    # Use that first event so immediately completed checklists have a zero lead time.
    created_at = events[0][1] if task.history_complete and events else parse_time(created)
    lead = (end - created_at).total_seconds() if created_at and end >= created_at else None
    reopens = sum(previous.status == "done" and current.status != "done"
        for (previous, _), (current, _) in zip(events, events[1:]))
    return TaskTiming(seconds, sorted(known), lead, reopens, task.history_complete)


def completed_in(task: Task, today: date, period: str) -> bool:
    if task.status != "done":
        return False
    if period == "all":
        return True
    try:
        completed = date.fromisoformat(task.completed_on or "")
    except ValueError:
        return False
    days = (today - completed).days
    return 0 <= days < {"today": 1, "week": 7, "month": 30}[period]
