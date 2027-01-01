"""Typed local database access; writes complete before UI state changes."""
from fletbase import database
from models import Task


class Storage:
    def __init__(self):
        self.db = database.local("dayboard")
        self.tasks = self.db.collection("tasks", model=Task)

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

    async def create(self, **fields) -> Task:
        ref = self.tasks.doc()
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
