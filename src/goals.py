"""Lightweight goal validation and derived progress."""
from models import GoalDraft, Task


def validate_goal(draft: GoalDraft) -> dict[str, str]:
    errors = {}
    if not draft.title.strip():
        errors["title"] = "Give this goal a title."
    elif len(draft.title.strip()) > 240:
        errors["title"] = "Keep the title under 240 characters."
    if any(len(title.strip()) > 240 for title in draft.tasks.splitlines()):
        errors["tasks"] = "Keep each task title under 240 characters."
    return errors


def goal_progress(tasks: list[Task]) -> tuple[int, int, bool]:
    done = sum(task.status == "done" for task in tasks)
    return done, len(tasks), bool(tasks) and done == len(tasks)
