"""Application contexts, lifecycle, and routes."""
import asyncio
import flet as ft
import theme
from components.screen import CompactContext
from components.pomodoro import PomodoroPanel
from services.backups import Backups
from state import AppState, StateContext
from storage import Storage
from views.home import HomeScreen
from views.task_detail import TaskDetailScreen
from views.task_form import TaskFormScreen
from views.archive import ArchiveScreen
from views.backup import BackupScreen

ROUTES = [
    ft.Route(component=HomeScreen, children=[
        ft.Route(path="tasks/new", component=TaskFormScreen, modal=True),
        ft.Route(path="tasks/:id", component=TaskDetailScreen, children=[
            ft.Route(path="edit", component=TaskFormScreen, modal=True),
        ]),
    ]),
    ft.Route(path="archive", component=ArchiveScreen),
    ft.Route(path="backup", component=BackupScreen),
]


def is_compact(width):
    return not width or width < theme.COMPACT_BREAKPOINT


@ft.component
def App():
    page = ft.context.page
    compact, set_compact = ft.use_state(lambda: is_compact(page.width))
    state, _ = ft.use_state(lambda: AppState(Storage(), Backups()))

    def watch_width():
        def on_resize(e):
            set_compact(is_compact(e.width))
        page.on_resize = on_resize
        return lambda: setattr(page, "on_resize", None)

    def watch_days():
        task = asyncio.create_task(state.watch_days())
        return task.cancel

    def watch_timer():
        task = asyncio.create_task(state.timer.watch())
        return task.cancel

    ft.use_dialog(ft.AlertDialog(
        title=ft.Text("Pomodoro timer"),
        content=PomodoroPanel(state.timer),
        scrollable=True,
        actions=[ft.TextButton("Close", key="pomodoro-close", on_click=state.timer.close)],
        on_dismiss=state.timer.close,
    ) if state.timer.is_open else None)
    ft.use_effect(watch_timer, [])
    ft.use_effect(watch_width, [])
    ft.use_effect(state.load, [])
    ft.use_effect(watch_days, [])
    return StateContext(state, lambda: CompactContext(
        compact, lambda: ft.Router(ROUTES, manage_views=True)))
