"""Observable application state and serialized persistence actions."""
import asyncio
import logging
from dataclasses import replace
from datetime import date, timedelta
import flet as ft
from backup import encode_backup, decode_backup
from agent_import import parse_bundle, receipt_json
from agent_storage import AgentImports
from models import Task, TaskDraft, Goal, AppSettings
from goals import validate_goal
from settings import validate_settings
from timer_state import PomodoroState
from task_history import transition
from tasks import local_now, parse_tags, roll_forward, validate, checklist_status, STATUSES, period_for
from task_priority import reorder_updates

log = logging.getLogger(f"app.{__name__}")


@ft.observable
class AppState:
    def __init__(self, storage, backups):
        self._storage = storage
        self._backups = backups
        self._lock = asyncio.Lock()
        self.timer = PomodoroState()
        self.settings = AppSettings()
        self.settings_status = "loading"
        self._settings_lock = asyncio.Lock()
        self.status = "loading"
        self.tasks: list[Task] = []
        self.task_index = {}
        self.goal_task_index = {}
        self.open_tasks: list[Task] = []
        self.board_tasks: list[Task] = []
        self.goals: list[Goal] = []
        self.created = {}
        self.today = date.today()
        self.durable = True
        self.rollover_error = ""

    def task(self, task_id):
        return self.task_index.get(task_id)

    def goal(self, goal_id):
        return next((g for g in self.goals if g.id == goal_id), None)

    def tasks_for_goal(self, goal_id):
        return self.goal_task_index.get(goal_id, [])

    def _set_tasks(self, tasks):
        index, groups, opened, board = {}, {}, [], []
        yesterday = (self.today - timedelta(days=1)).isoformat()
        for task in tasks:
            index[task.id] = task
            groups.setdefault(task.goal_id, []).append(task)
            if task.status != "done":
                opened.append(task)
            if task.status != "done" or (task.completed_on and task.completed_on >= yesterday):
                board.append(task)
        self.task_index, self.goal_task_index = index, groups
        self.open_tasks, self.board_tasks = opened, board
        self.tasks = tasks

    def _replace_task(self, task):
        self._set_tasks([task if item.id == task.id else item for item in self.tasks])

    async def _refresh(self):
        tasks, created = await self._storage.load_tasks()
        goals = await self._storage.load_goals()
        self._set_tasks(tasks)
        self.created = created
        self.goals = goals

    async def load_preferences(self):
        self.settings_status = "loading"
        try:
            async with self._settings_lock:
                self.settings = await self._storage.load_settings()
                self.timer.configure(self.settings)
            self.settings_status = "ready"
        except Exception:
            log.exception("loading settings failed")
            self.settings_status = "error"

    async def update_settings(self, **changes):
        async with self._settings_lock:
            updated = validate_settings(replace(self.settings, **changes))
            await self._storage.save_settings(updated)
            self.settings = updated
            self.timer.configure(updated)

    async def load(self):
        self.status = "loading"
        await self.load_preferences()
        try:
            async with self._lock:
                await self._storage.open()
                await self._refresh()
                await self._rollover()
                self.durable = self._storage.db.durable
            self.status = "ready"
        except Exception:
            log.exception("loading tasks failed")
            self.status = "error"

    async def _rollover(self):
        today = date.today()
        changed = [roll_forward(t, today) for t in self.open_tasks if t.scheduled < today.isoformat()]
        await self._storage.save_many(changed)
        day_changed = self.today != today
        self.today = today
        if changed or day_changed:
            updates = {task.id: task for task in changed}
            self._set_tasks([updates.get(task.id, task) for task in self.tasks])
        self.rollover_error = ""
        if changed:
            log.debug("rolled %s unfinished tasks into today", len(changed))

    async def watch_days(self):
        while True:
            await asyncio.sleep(15)
            if self.status != "ready" or self.today == date.today():
                continue
            try:
                async with self._lock:
                    await self._rollover()
            except Exception:
                log.exception("day rollover failed")
                self.rollover_error = "The day changed, but tasks couldn't be moved. Retry from the board."

    async def refresh_day(self):
        async with self._lock:
            await self._rollover()

    async def save_draft(self, draft: TaskDraft, task_id=None):
        errors = validate(draft)
        if errors:
            raise ValueError(next(iter(errors.values())))
        async with self._lock:
            await self._rollover()
            existing = self.task(task_id)
            if task_id and not existing:
                raise ValueError("This task no longer exists.")
            scheduled = (self.today + timedelta(days=draft.period == "tomorrow")).isoformat()
            if draft.goal_id and not self.goal(draft.goal_id):
                raise ValueError("This goal no longer exists. Choose another goal or No goal.")
            fields = dict(title=draft.title.strip(), description=draft.description,
                          notes=draft.notes, tags=parse_tags(draft.tags),
                          goal_id=draft.goal_id, checklist=list(draft.checklist))
            if existing:
                if existing.status != "done":
                    fields["scheduled"] = scheduled
                task = checklist_status(replace(existing, **fields), self.today)
                await self._storage.save(task)
            else:
                complete = bool(draft.checklist) and all(item.done for item in draft.checklist)
                task, created = await self._storage.create(**fields, scheduled=self.today.isoformat() if complete else scheduled,
                    status="done" if complete else "new", completed_on=self.today.isoformat() if complete else None,
                    status_changed=local_now())
                self.created = {**self.created, task.id: created}
            if existing:
                self._replace_task(task)
            else:
                self._set_tasks([task, *self.tasks])
            return task

    async def change_status(self, task_id: str, status: str):
        if status not in STATUSES:
            raise ValueError("Unknown task status.")
        async with self._lock:
            await self._rollover()
            task = self.task(task_id)
            if not task:
                raise ValueError("Task not found.")
            if task.status == status:
                return
            checklist = list(task.checklist)
            if status == "done":
                checklist = [replace(item, done=True) for item in checklist]
            elif checklist and all(item.done for item in checklist):
                checklist[0] = replace(checklist[0], done=False)
            task = transition(replace(task, checklist=checklist), status, self.today)
            await self._storage.save(task)
            self._replace_task(task)

    async def move_task(self, task_id: str, tomorrow: bool):
        async with self._lock:
            await self._rollover()
            task = self.task(task_id)
            if not task or task.status == "done":
                raise ValueError("Only unfinished tasks can be rescheduled.")
            task = replace(task, scheduled=(self.today + timedelta(days=tomorrow)).isoformat())
            await self._storage.save(task)
            self._replace_task(task)

    async def reorder_task(self, task_id, target_id, period, after=False):
        async with self._lock:
            await self._rollover()
            column = [task for task in self.board_tasks if period_for(task, self.today) == period]
            ids = {task.id for task in column}
            if task_id not in ids or target_id not in ids:
                raise ValueError("The board changed. Please try again.")
            changed = reorder_updates(column, task_id, target_id, after)
            await self._storage.save_priorities(changed)
            if changed:
                updates = {task.id: task for task in changed}
                self._set_tasks([updates.get(task.id, task) for task in self.tasks])

    async def save_goal(self, draft, goal_id=None):
        errors = validate_goal(draft)
        if errors:
            raise ValueError(next(iter(errors.values())))
        async with self._lock:
            await self._rollover()
            if goal_id and not self.goal(goal_id):
                raise ValueError("This goal no longer exists.")
            goal, new_refs = await self._storage.save_goal(draft, goal_id, self.today.isoformat(), local_now())
            self.goals = [goal if item.id == goal.id else item for item in self.goals] if goal_id else [goal, *self.goals]
            if new_refs:
                # Read only newly created tasks, not the entire historical workspace.
                try:
                    snapshots = []
                    for offset in range(0, len(new_refs), 50):
                        snapshots.extend(await asyncio.gather(*(ref.get() for ref in new_refs[offset:offset + 50])))
                    self.created = {**self.created, **{s.id: s.created_at for s in snapshots}}
                    self._set_tasks([*[s.value for s in snapshots], *self.tasks])
                except Exception:
                    await self._refresh()
            return goal

    async def link_goal(self, task_id, goal_id):
        async with self._lock:
            if goal_id and not self.goal(goal_id):
                raise ValueError("Goal not found.")
            task = self.task(task_id)
            if not task:
                raise ValueError("Task not found.")
            updated = replace(task, goal_id=goal_id)
            await self._storage.save(updated)
            self._replace_task(updated)

    async def save_checklist(self, task_id, checklist):
        if any(not item.title.strip() for item in checklist):
            raise ValueError("Checklist items need a title.")
        async with self._lock:
            await self._rollover()
            task = self.task(task_id)
            if not task:
                raise ValueError("Task not found.")
            updated = checklist_status(replace(task, checklist=checklist), self.today)
            await self._storage.save(updated)
            self._replace_task(updated)

    async def pick_agent_bundle(self):
        return await self._backups.pick(self.settings.language, agent=True)

    async def import_agent_bundle(self, raw):
        bundle = parse_bundle(raw)
        async with self._lock:
            receipt, created = await AgentImports(self._storage).commit(bundle,
                {goal.id for goal in self.goals}, date.today(), local_now())
            await self._refresh()
            await self._rollover()
        return receipt_json(receipt, created)

    async def save_agent_receipt(self, text):
        return await self._backups.save(text.encode("utf-8"), self.settings.language, receipt=True)

    async def export_backup(self):
        async with self._lock:
            await self._rollover()
            data = encode_backup(await self._storage.export_archive())
        return await self._backups.save(data, self.settings.language)

    async def import_backup(self):
        data = await self._backups.pick(self.settings.language)
        if data is None:
            return None
        archive = decode_backup(data)
        async with self._lock:
            count = await self._storage.import_archive(archive)
            await self._refresh()
            await self._rollover()
        return count


StateContext = ft.create_context(None)
