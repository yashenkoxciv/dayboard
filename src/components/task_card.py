"""Compact desktop task rows, status labels, and outlined tags."""
import flet as ft
import theme
from models import Task
from tasks import STATUSES
from state import StateContext
from components.feedback import run_action


@ft.component
def Tag(label: str):
    return ft.Container(max_width=theme.TAG_WIDTH,
        padding=ft.Padding.symmetric(horizontal=theme.Space.S, vertical=theme.Space.XS),
        border_radius=theme.Radius.S,
        border=ft.Border.all(theme.BORDER_WIDTH, ft.Colors.OUTLINE_VARIANT),
        bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
        content=ft.Text(label, theme_style=theme.Text.LABEL, color=ft.Colors.ON_SURFACE,
                        max_lines=1, overflow=ft.TextOverflow.ELLIPSIS))


@ft.component
def StatusLabel(status: str):
    return ft.Row(tight=True, spacing=theme.Space.S, controls=[
        ft.Icon(ft.Icons.CHECK_CIRCLE if status == "done" else ft.Icons.SCHEDULE,
                size=theme.ICON_SIZE, color=ft.Colors.PRIMARY if status != "new" else ft.Colors.OUTLINE),
        ft.Text(STATUSES.get(status, status), theme_style=theme.Text.LABEL,
                color=ft.Colors.ON_SURFACE_VARIANT),
    ])


@ft.component
def TaskCard(task: Task):
    state = ft.use_context(StateContext)
    page = ft.context.page
    busy, set_busy = ft.use_state(False)
    is_tomorrow = task.scheduled > state.today.isoformat()

    def open_task():
        page.navigate(f"/tasks/{task.id}")

    async def advance():
        set_busy(True)
        await run_action(state.change_status(task.id, "ongoing" if task.status == "new" else "done"),
                         "Couldn't update this task. Please try again.")
        set_busy(False)

    async def move():
        set_busy(True)
        await run_action(state.move_task(task.id, not is_tomorrow), "Couldn't move this task.")
        set_busy(False)

    buttons = []
    if task.status != "done":
        for icon, tooltip, handler in [
            (ft.Icons.CALENDAR_TODAY if is_tomorrow else ft.Icons.ARROW_FORWARD,
             "Move to today" if is_tomorrow else "Move to tomorrow", move),
            (ft.Icons.SCHEDULE if task.status == "new" else ft.Icons.CHECK_CIRCLE,
             "Start task" if task.status == "new" else "Mark done", advance),
        ]:
            buttons.append(ft.IconButton(icon, tooltip=tooltip, on_click=handler,
                disabled=busy, icon_size=theme.ICON_SIZE, padding=theme.Space.XS,
                visual_density=ft.VisualDensity.COMPACT,
                size_constraints=ft.BoxConstraints(min_width=theme.ACTION_SIZE, max_width=theme.ACTION_SIZE,
                    min_height=theme.ACTION_SIZE, max_height=theme.ACTION_SIZE)))
    return ft.Container(on_click=open_task, tooltip="Open task",
        bgcolor=ft.Colors.SURFACE,
        border=ft.Border.only(bottom=ft.BorderSide(theme.BORDER_WIDTH, ft.Colors.OUTLINE_VARIANT)),
        padding=theme.Space.M,
        content=ft.Column(tight=True, spacing=theme.Space.S,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                ft.Row(spacing=theme.Space.S, controls=[
                    ft.Text(task.title, expand=True, max_lines=2, overflow=ft.TextOverflow.ELLIPSIS,
                            weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE),
                    *buttons,
                ]),
                ft.Row(wrap=True, spacing=theme.Space.M, run_spacing=theme.Space.S,
                       controls=[StatusLabel(task.status),
                           *([Tag(f"Goal: {state.goal(task.goal_id).title}")] if state.goal(task.goal_id) else []),
                           *([Tag(f"Checklist {sum(item.done for item in task.checklist)}/{len(task.checklist)}")]
                               if task.checklist else []),
                           *[Tag(tag, key=tag) for tag in task.tags]]),
            ]))
