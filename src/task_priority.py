"""Stable board ordering and sparse integer ranks for drag-to-prioritize."""
from dataclasses import replace
from models import Task

RANK_STEP = 1024


def priority_key(task: Task):
    # Unranked/older tasks retain the original status/title ordering.
    return (task.priority_order, {"ongoing": 0, "new": 1, "done": 2}.get(task.status, 3),
            task.title.casefold(), task.id)


def reorder_updates(tasks: list[Task], task_id: str, target_id: str, after: bool) -> list[Task]:
    """Move one task relative to another, retaining every other task's order."""
    ordered = sorted(tasks, key=priority_key)
    by_id = {task.id: task for task in ordered}
    if task_id not in by_id or target_id not in by_id or task_id == target_id:
        return []
    moved = by_id[task_id]
    result = [task for task in ordered if task.id != task_id]
    position = next(i for i, task in enumerate(result) if task.id == target_id) + int(after)
    result.insert(position, moved)
    if [task.id for task in ordered] == [task.id for task in result]:
        return []
    previous = result[position - 1].priority_order if position else None
    following = result[position + 1].priority_order if position + 1 < len(result) else None
    if previous is None:
        rank = following - RANK_STEP
    elif following is None:
        rank = previous + RANK_STEP
    elif following - previous > 1:
        rank = (previous + following) // 2
    else:
        # Allocate gaps on the first middle drop or when a gap is exhausted.
        return [replace(task, priority_order=i * RANK_STEP)
                for i, task in enumerate(result, start=1) if task.priority_order != i * RANK_STEP]
    return [replace(moved, priority_order=rank)]
