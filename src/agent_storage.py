"""Atomic create-only imports with durable, workspace-local replay protection."""
from datetime import timedelta
from fletbase import database
from agent_import import InvalidAgentBundle
from agent_models import AgentReceipt
from models import Goal, Task, ChecklistItem, StatusEvent


class AgentImports:
    def __init__(self, storage):
        self.storage = storage
        self.receipts = storage.db.collection("agent_imports", model=AgentReceipt)

    async def commit(self, bundle, known_goals, today, now):
        previous = await self.receipts.where(
            database.field("import_id") == bundle.import_id).limit(1).get()
        if previous:
            receipt = previous[0].value
            if receipt.digest != bundle.digest:
                raise InvalidAgentBundle("This import_id was already used with different content. Use a new import_id for new work.")
            return receipt, False
        for task in bundle.tasks:
            if task.goal_id and task.goal_id not in known_goals:
                raise InvalidAgentBundle(f"tasks[{task.key}].goal_id: goal does not exist in this workspace.")
        batch = self.storage.db.batch()
        goal_ids, task_ids = {}, {}
        for spec in bundle.goals:
            ref = self.storage.goals.doc()
            goal_ids[spec.key] = ref.id
            batch.set(ref, Goal(ref.id, spec.title, spec.description))
        for spec in bundle.tasks:
            ref = self.storage.tasks.doc()
            task_ids[spec.key] = ref.id
            scheduled = (today + timedelta(days=spec.period == "tomorrow")).isoformat()
            batch.set(ref, Task(id=ref.id, title=spec.title, description=spec.description,
                notes=spec.notes, tags=spec.tags, scheduled=scheduled,
                goal_id=goal_ids.get(spec.goal_key) if spec.goal_key else spec.goal_id,
                checklist=[ChecklistItem(title) for title in spec.checklist], status_changed=now,
                status_history=[StatusEvent("new", now, "created")], history_complete=True))
        ref = self.receipts.doc()
        receipt = AgentReceipt(ref.id, bundle.import_id, bundle.source, bundle.digest, goal_ids, task_ids)
        batch.set(ref, receipt)
        # The receipt and created records either all commit or none do.
        await batch.commit()
        return receipt, True
