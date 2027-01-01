"""Task cards, status labels, and tag chips."""
import flet as ft
import theme
from models import Task
from tasks import STATUSES
from state import StateContext
from components.feedback import run_action


@ft.component
def Tag(label: str):
    return ft.Container(
        max_width=theme.TAG_WIDTH,
        padding=ft.Padding.symmetric(horizontal=theme.Space.S, vertical=theme.Space.XS),
        border_radius=theme.Radius.S, bgcolor=ft.Colors.SURFACE_CONTAINER_HIGH,
        content=ft.Text(label, theme_style=theme.Text.LABEL,
                        color=ft.Colors.ON_SURFACE, max_lines=2, overflow=ft.TextOverflow.ELLIPSIS),
    )


@ft.component
def StatusLabel(status: str):
    return ft.Row(tight=True, spacing=theme.Space.XS, controls=[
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

    controls = [StatusLabel(task.status), ft.Container(expand=True)]
    if task.status != "done":
        controls.extend([
            ft.IconButton(ft.Icons.CALENDAR_TODAY if is_tomorrow else ft.Icons.ARROW_FORWARD,
                          tooltip="Move to today" if is_tomorrow else "Move to tomorrow",
                          icon_size=theme.ICON_SIZE, on_click=move, disabled=busy),
            ft.IconButton(ft.Icons.SCHEDULE if task.status == "new" else ft.Icons.CHECK_CIRCLE,
                          tooltip="Start task" if task.status == "new" else "Mark done",
                          icon_size=theme.ICON_SIZE, icon_color=ft.Colors.PRIMARY,
                          on_click=advance, disabled=busy),
        ])
    return ft.Container(
        on_click=open_task, tooltip="Open task",
        bgcolor=ft.Colors.SURFACE, border_radius=theme.Radius.M,
        border=ft.Border.all(theme.BORDER_WIDTH, ft.Colors.with_opacity(0.18, ft.Colors.OUTLINE)),
        padding=theme.Space.L,
        content=ft.Column(tight=True, spacing=theme.Space.M, controls=[
            ft.Container(content=ft.Column(
                tight=True, spacing=theme.Space.M, horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                controls=[
                    ft.Text(task.title, theme_style=theme.Text.TITLE, color=ft.Colors.ON_SURFACE),
                    ft.Row(wrap=True, spacing=theme.Space.XS, run_spacing=theme.Space.XS,
                           controls=[Tag(tag, key=tag) for tag in task.tags]),
                ])),
            ft.Divider(color=ft.Colors.with_opacity(0.12, ft.Colors.OUTLINE)),
            ft.Row(spacing=theme.Space.XS, controls=controls),
        ]),
    )
