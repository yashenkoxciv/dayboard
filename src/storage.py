"""Typed local database access; writes complete before UI state changes."""
import json
from dataclasses import asdict
import flet as ft
from fletbase import database
from models import Task, Goal, AppSettings, StatusEvent
from settings import settings_from_data

PREFERENCES_KEY = "dayboard.preferences"
PREFERENCES_VERSION = 1


class Storage:
    def __init__(self):
        self.prefs = ft.SharedPreferences()
        self.db = database.local("dayboard")
        self.tasks = self.db.collection("tasks", model=Task)
        self.goals = self.db.collection("goals", model=Goal)

    async def load_settings(self) -> AppSettings:
        raw = await self.prefs.get(PREFERENCES_KEY)
        if raw is None:
            return AppSettings()
        payload = json.loads(raw)
        if not isinstance(payload, dict) or payload.get("version") != PREFERENCES_VERSION:
            raise ValueError("Unsupported settings version.")
        return settings_from_data(payload.get("settings"))

    async def save_settings(self, settings: AppSettings):
        saved = await self.prefs.set(PREFERENCES_KEY, json.dumps({
            "version": PREFERENCES_VERSION, "settings": asdict(settings)}))
        if not saved:
            raise OSError("Couldn't write application settings.")

    async def open(self):
        await self.db.open()

    async def load_tasks(self):
        query = self.tasks.order_by("@created_at", database.Direction.DESC).limit(1000)
        page = await query.get()
        snapshots = list(page)
        while len(page) == 1000:
            page = await query.start_after(page[-1]).get()
            snapshots.extend(page)
        return [s.value for s in snapshots], {s.id: s.created_at for s in snapshots}

    async def load_goals(self):
        query = self.goals.order_by("@created_at", database.Direction.DESC).limit(1000)
        page = await query.get()
        snapshots = list(page)
        while len(page) == 1000:
            page = await query.start_after(page[-1]).get()
            snapshots.extend(page)
        return [s.value for s in snapshots]

    async def save_goal(self, draft, goal_id, scheduled, now):
        ref = self.goals.doc(goal_id) if goal_id else self.goals.doc()
        goal = Goal(id=ref.id, title=draft.title.strip(), description=draft.description)
        batch = self.db.batch()
        batch.set(ref, goal)
        for title in draft.tasks.splitlines():
            if title.strip():
                task_ref = self.tasks.doc()
                batch.set(task_ref, Task(id=task_ref.id, title=title.strip(),
                    tags=["personal"], goal_id=goal.id, scheduled=scheduled, status_changed=now,
                    status_history=[StatusEvent("new", now, "created")], history_complete=True))
        await batch.commit()
        return goal

    async def create(self, **fields) -> Task:
        ref = self.tasks.doc()
        fields["status_history"] = [StatusEvent(fields.get("status", "new"), fields["status_changed"],
            "checklist" if fields.get("status") == "done" else "created")]
        fields["history_complete"] = True
        task = Task(id=ref.id, **fields)
        await ref.set(task)
        return task

    async def save(self, task: Task):
        await self.tasks.doc(task.id).set(task)

    async def save_many(self, tasks: list[Task]):
        if not tasks:
            return
        batch = self.db.batch()
        for task in tasks:
            batch.set(self.tasks.doc(task.id), task)
        await batch.commit()

    async def export_archive(self) -> bytes:
        return await self.db.export_to()

    async def import_archive(self, data: bytes) -> int:
        report = await self.db.import_from(data, on_conflict=database.OnConflict.SKIP)
        return report.created
