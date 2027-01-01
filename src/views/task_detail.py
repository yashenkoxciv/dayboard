"""Task information, notes, dates, and workflow actions."""
import flet as ft
import theme
from state import StateContext
from tasks import period_for, timestamp_label
from components.screen import Screen, PrimaryAction
from components.states import LoadingState, ErrorState, EmptyState
from components.task_card import StatusLabel, Tag
from components.task_actions import TaskActions
from components.checklist import TaskChecklist


@ft.component
def InformationSection(title: str, text: str):
    return ft.Container(padding=theme.Space.XL, border_radius=theme.Radius.L,
        bgcolor=ft.Colors.SURFACE,
        border=ft.Border.all(theme.BORDER_WIDTH, ft.Colors.OUTLINE_VARIANT),
        content=ft.Column(tight=True, spacing=theme.Space.M,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                ft.Text(title, theme_style=theme.Text.TITLE, color=ft.Colors.ON_SURFACE),
                ft.Text(text or f"No {title.lower()} yet. Add some in Edit task.",
                        selectable=True, color=ft.Colors.ON_SURFACE if text else ft.Colors.ON_SURFACE_VARIANT),
            ]))


@ft.component
def TaskDetailScreen():
    state = ft.use_context(StateContext)
    page = ft.context.page
    task_id = ft.use_route_params()["id"]
    task = state.task(task_id)
    primary = None
    if state.status == "loading":
        body = LoadingState()
    elif state.status == "error":
        body = ErrorState("Couldn't load your tasks.", state.load)
    elif not task:
        body = EmptyState(ft.Icons.SEARCH, "Task not found", "This task may not be on this device. Return to the board.")
    else:
        primary = PrimaryAction("Edit task", ft.Icons.EDIT, lambda: page.navigate(f"/tasks/{task_id}/edit"))
        body = ft.Container(expand=True, max_width=theme.FORM_WIDTH,
            content=ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=theme.Space.XL,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                    ft.Container(height=theme.Space.S),
                    ft.Row(wrap=True, controls=[StatusLabel(task.status), Tag(period_for(task, state.today))]),
                    ft.Text(task.title, theme_style=theme.Text.HEADLINE, weight=ft.FontWeight.W_600, selectable=True),
                    ft.Row(wrap=True, spacing=theme.Space.S, run_spacing=theme.Space.S,
                           controls=[Tag(tag, key=tag) for tag in task.tags]),
                    *([ft.TextButton(f"Goal · {state.goal(task.goal_id).title}",
                        style=ft.ButtonStyle(alignment=ft.Alignment.CENTER_LEFT),
                        on_click=lambda: page.navigate(f"/goals/{task.goal_id}"))] if state.goal(task.goal_id) else []),
                    TaskActions(task),
                    TaskChecklist(task, key=task.id),
                    InformationSection("Description", task.description),
                    InformationSection("Notes", task.notes),
                    ft.Column(tight=True, spacing=theme.Space.S, controls=[
                        ft.Text("TASK TIMELINE", theme_style=theme.Text.LABEL, color=ft.Colors.ON_SURFACE_VARIANT),
                        ft.Text(f"Created  ·  {timestamp_label(state.created.get(task.id))}"),
                        ft.Text(f"Status changed  ·  {timestamp_label(task.status_changed)}"),
                        ft.Text(f"Completed  ·  {task.completed_on}" if task.status == "done" else f"Planned for  ·  {task.scheduled}"),
                    ]),
                    ft.Container(height=theme.Space.XL),
                ]))
    return Screen("Task details", body, primary=primary)
