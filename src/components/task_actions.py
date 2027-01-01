"""State transitions and rescheduling in a task's detail view."""
import flet as ft
import theme
from state import StateContext
from models import Task
from components.feedback import use_feedback
from i18n import use_translation


@ft.component
def TaskActions(task: Task):
    t = use_translation()
    run_action, show_message = use_feedback()
    state = ft.use_context(StateContext)
    busy, set_busy = ft.use_state(False)
    tomorrow = task.scheduled > state.today.isoformat()

    async def change():
        set_busy(True)
        target = "done" if task.status == "ongoing" else "ongoing"
        ok, _ = await run_action(state.change_status(task.id, target), "Couldn't change the task's status.")
        set_busy(False)
        if ok:
            show_message("Task completed." if target == "done" else "Task is now ongoing, in Today.")

    async def move():
        set_busy(True)
        ok, _ = await run_action(state.move_task(task.id, not tomorrow), "Couldn't move this task.")
        set_busy(False)
        if ok:
            show_message("Moved to Today." if tomorrow else "Moved to Tomorrow.")

    return ft.Row(wrap=True, spacing=theme.Space.M, controls=[
        ft.FilledButton(t({"new": "Start task", "ongoing": "Mark done", "done": "Reopen task"}[task.status]),
                        key="change-status", icon={"new": ft.Icons.PLAY_CIRCLE, "ongoing": ft.Icons.CHECK_CIRCLE,
                                                   "done": ft.Icons.REPLAY}[task.status],
                        on_click=change, disabled=busy),
        *([ft.OutlinedButton(t("Move to today" if tomorrow else "Move to tomorrow"), key="move-task",
                             icon=ft.Icons.CALENDAR_TODAY if tomorrow else ft.Icons.NORTH_EAST,
                             on_click=move, disabled=busy)] if task.status != "done" else []),
    ])
