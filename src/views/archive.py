"""Completed work, kept beyond the three-day board."""
import flet as ft
import theme
from i18n import use_translation
from state import StateContext
from tasks import matches, period_for
from components.screen import Screen
from components.states import LoadingState, ErrorState, EmptyState
from components.task_card import TaskCard
from components.pagination import use_pagination


@ft.component
def ArchiveScreen():
    t = use_translation()
    state = ft.use_context(StateContext)
    query, set_query = ft.use_state("")
    tasks = sorted([t for t in state.tasks if period_for(t, state.today) == "Archive" and matches(t, query)],
                   key=lambda t: t.completed_on or "", reverse=True)
    visible, pagination = use_pagination(tasks, query)
    if state.status == "loading":
        body = LoadingState()
    elif state.status == "error":
        body = ErrorState("Your tasks couldn't be loaded.", state.load)
    else:
        entries = []
        last_day = None
        for task in visible:
            if task.completed_on != last_day:
                last_day = task.completed_on
                entries.append(ft.Text(t.date(last_day) if last_day else t("Completed"), theme_style=theme.Text.TITLE))
            entries.append(TaskCard(task, key=task.id))
        body = ft.Column(expand=True, spacing=theme.Space.L,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                ft.Container(height=theme.Space.S),
                ft.Text(t("Completed tasks"), theme_style=theme.Text.HEADLINE),
                ft.Text(t("Completed tasks older than yesterday. All your notes, kept with them."),
                        color=ft.Colors.ON_SURFACE_VARIANT),
                ft.TextField(key="archive-search", hint_text=t("Search the archive…"), prefix_icon=ft.Icons.SEARCH,
                             value=query, on_change=lambda e: set_query(e.control.value)),
                pagination,
                ft.ListView(expand=True, spacing=theme.Space.S, controls=entries) if entries else EmptyState(
                    ft.Icons.ARCHIVE, "No matches" if query else "Archive is empty",
                    "Try a different search." if query else "Older completed tasks will find their way here automatically."),
            ])
    return Screen("Archive", body, tab="/archive")
