"""Link existing tasks without making goals mandatory."""
import flet as ft
import theme
from state import StateContext
from components.feedback import run_action
from components.task_card import StatusLabel


@ft.component
def GoalTaskRow(task):
    state = ft.use_context(StateContext)
    page = ft.context.page
    busy, set_busy = ft.use_state(False)

    async def unlink():
        set_busy(True)
        await run_action(state.link_goal(task.id, None), "Couldn't unlink this task.")
        set_busy(False)

    return ft.Container(padding=theme.Space.M, bgcolor=ft.Colors.SURFACE,
        border=ft.Border.all(theme.BORDER_WIDTH, ft.Colors.OUTLINE_VARIANT),
        content=ft.Row(controls=[
            ft.TextButton(ft.Text(task.title, max_lines=2, overflow=ft.TextOverflow.ELLIPSIS),
                expand=True, style=ft.ButtonStyle(alignment=ft.Alignment.CENTER_LEFT),
                on_click=lambda: page.navigate(f"/tasks/{task.id}")),
            StatusLabel(task.status),
            ft.TextButton("Unlink", tooltip="Keep this task, but remove it from this goal", on_click=unlink, disabled=busy),
        ]))


@ft.component
def LinkGoalTask(goal):
    state = ft.use_context(StateContext)
    selected, set_selected = ft.use_state("")
    busy, set_busy = ft.use_state(False)
    available = [task for task in state.tasks if not task.goal_id or not state.goal(task.goal_id)]
    valid = any(task.id == selected for task in available)

    async def link():
        if not valid or busy:
            return
        set_busy(True)
        ok, _ = await run_action(state.link_goal(selected, goal.id), "Couldn't link this task.")
        set_busy(False)
        if ok:
            set_selected("")

    if not available:
        return ft.Text("To move a task from another goal, change its Goal in Edit task.", color=ft.Colors.ON_SURFACE_VARIANT)
    return ft.Column(tight=True, spacing=theme.Space.M,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
            ft.Text("Link an existing task", theme_style=theme.Text.TITLE),
            ft.Row(controls=[ft.Dropdown(label="Unassigned task", value=selected if valid else None,
                expand=True, disabled=busy, options=[ft.DropdownOption(key=task.id, text=task.title) for task in available],
                on_select=lambda e: set_selected(e.control.value)),
                ft.OutlinedButton("Link task", on_click=link, disabled=busy or not valid)]),
        ])
