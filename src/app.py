"""Application contexts, lifecycle, and routes."""
import asyncio
import logging
import flet as ft
import theme
from components.screen import CompactContext
from components.pomodoro import PomodoroPanel
from services.backups import Backups
from state import AppState, StateContext
from storage import Storage
from timer_state import TimerContext
from i18n import Translator, TranslationContext, use_translation
from views.home import HomeScreen
from views.task_detail import TaskDetailScreen
from views.task_form import TaskFormScreen
from views.archive import ArchiveScreen
from views.summary import SummaryScreen
from views.backup import BackupScreen
from views.agent_import import AgentImportScreen
from views.settings import SettingsScreen
from views.goals import GoalsScreen
from views.goal_detail import GoalDetailScreen
from views.goal_form import GoalFormScreen

ROUTES = [
    ft.Route(component=HomeScreen, children=[
        ft.Route(path="tasks/new", component=TaskFormScreen, modal=True),
        ft.Route(path="tasks/:id", component=TaskDetailScreen, children=[
            ft.Route(path="edit", component=TaskFormScreen, modal=True),
        ]),
    ]),
    ft.Route(path="goals", component=GoalsScreen, children=[
        ft.Route(path="new", component=GoalFormScreen, modal=True),
        ft.Route(path=":goal_id", component=GoalDetailScreen, children=[
            ft.Route(path="edit", component=GoalFormScreen, modal=True),
            ft.Route(path="tasks/new", component=TaskFormScreen, modal=True),
        ]),
    ]),
    ft.Route(path="archive", component=ArchiveScreen),
    ft.Route(path="summary", component=SummaryScreen),
    ft.Route(path="backup", component=BackupScreen, children=[
        ft.Route(path="agents", component=AgentImportScreen),
    ]),
    ft.Route(path="settings", component=SettingsScreen),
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

    ft.use_effect(watch_timer, [])
    ft.use_effect(watch_width, [])
    ft.use_effect(state.load, [])
    ft.use_effect(watch_days, [])
    return StateContext(state, lambda: TimerContext(state.timer,
        lambda: CompactContext(compact, LocalizedViews)))


@ft.component
def LocalizedViews():
    state = ft.use_context(StateContext)
    return TranslationContext(Translator(state.settings.language), ApplicationViews)


@ft.component
def ApplicationViews():
    t = use_translation()
    # The timer has its own context: nested observables don't notify AppState.
    timer = ft.use_context(TimerContext)
    state = ft.use_context(StateContext)
    page = ft.context.page

    def apply_theme():
        page.theme_mode = {"light": ft.ThemeMode.LIGHT, "dark": ft.ThemeMode.DARK,
                           "system": ft.ThemeMode.SYSTEM}[state.settings.theme_mode]

    def apply_language():
        page.locale_configuration = ft.LocaleConfiguration(
            supported_locales=[ft.Locale(language_code=code) for code in ("en", "ru", "kk")],
            current_locale=ft.Locale(language_code=t.language))

    ft.use_effect(apply_theme, [state.settings.theme_mode])
    ft.use_effect(apply_language, [t.language])
    logging.getLogger("app.dialog").debug("Render timer dialog: %s", timer.is_open)
    ft.use_dialog(ft.AlertDialog(
        title=ft.Text(t("Pomodoro timer"), theme_style=theme.Text.TITLE),
        shape=ft.RoundedRectangleBorder(radius=theme.Radius.L),
        bgcolor=ft.Colors.SURFACE,
        content=PomodoroPanel(),
        scrollable=True,
        actions=[ft.TextButton(t("Close"), key="pomodoro-close", on_click=timer.close)],
        on_dismiss=timer.close,
    ) if timer.is_open else None)
    return ft.Router(ROUTES, manage_views=True)
