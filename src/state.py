"""Observable application state and serialized persistence actions."""
import asyncio
import logging
from dataclasses import replace
from datetime import date, timedelta
import flet as ft
from backup import encode_backup, decode_backup
from models import Task, TaskDraft, Goal, AppSettings
from goals import validate_goal
from settings import validate_settings
from timer_state import PomodoroState
from tasks import local_now, parse_tags, roll_forward, validate, checklist_status, STATUSES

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
        self.goals: list[Goal] = []
        self.created = {}
        self.today = date.today()
        self.durable = True
        self.rollover_error = ""

    def task(self, task_id):
        return next((t for t in self.tasks if t.id == task_id), None)

    def goal(self, goal_id):
        return next((g for g in self.goals if g.id == goal_id), None)

    async def _refresh(self):
        tasks, created = await self._storage.load_tasks()
        goals = await self._storage.load_goals()
        self.tasks = tasks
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
        updated = [roll_forward(t, today) for t in self.tasks]
        changed = [new for old, new in zip(self.tasks, updated) if old != new]
        await self._storage.save_many(changed)
        self.tasks = updated
        self.today = today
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
                task = await self._storage.create(**fields, scheduled=self.today.isoformat() if complete else scheduled,
                    status="done" if complete else "new", completed_on=self.today.isoformat() if complete else None,
                    status_changed=local_now())
            await self._refresh()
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
            task = replace(task, checklist=checklist, status=status, status_changed=local_now(),
                           completed_on=self.today.isoformat() if status == "done" else None,
                           scheduled=self.today.isoformat())
            await self._storage.save(task)
            self.tasks = [task if t.id == task_id else t for t in self.tasks]

    async def move_task(self, task_id: str, tomorrow: bool):
        async with self._lock:
            await self._rollover()
            task = self.task(task_id)
            if not task or task.status == "done":
                raise ValueError("Only unfinished tasks can be rescheduled.")
            task = replace(task, scheduled=(self.today + timedelta(days=tomorrow)).isoformat())
            await self._storage.save(task)
            self.tasks = [task if t.id == task_id else t for t in self.tasks]

    async def save_goal(self, draft, goal_id=None):
        errors = validate_goal(draft)
        if errors:
            raise ValueError(next(iter(errors.values())))
        async with self._lock:
            await self._rollover()
            if goal_id and not self.goal(goal_id):
                raise ValueError("This goal no longer exists.")
            goal = await self._storage.save_goal(draft, goal_id, self.today.isoformat(), local_now())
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
            self.tasks = [updated if t.id == task_id else t for t in self.tasks]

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
            self.tasks = [updated if t.id == task_id else t for t in self.tasks]

    async def export_backup(self):
        async with self._lock:
            await self._rollover()
            data = encode_backup(await self._storage.export_archive())
        return await self._backups.save(data)

    async def import_backup(self):
        data = await self._backups.pick()
        if data is None:
            return None
        archive = decode_backup(data)
        async with self._lock:
            count = await self._storage.import_archive(archive)
            await self._refresh()
            await self._rollover()
        return count


StateContext = ft.create_context(None)
