"""Desktop task workspace with a filter toolbar and three day panes."""
import flet as ft
import theme
from state import StateContext
from tasks import PERIODS, period_for, matches
from components.screen import Screen, PrimaryAction, CompactContext
from components.period_panel import PeriodPanel
from components.states import LoadingState, ErrorState
from components.feedback import use_feedback
from i18n import use_translation


@ft.component
def BoardHeader():
    t = use_translation()
    state = ft.use_context(StateContext)
    today_tasks = [t for t in state.board_tasks if period_for(t, state.today) == "Today"]
    done = sum(t.status == "done" for t in today_tasks)
    return ft.Column(tight=True, spacing=theme.Space.XS, controls=[
        ft.Text(t("Tasks — {date}", date=t.date(state.today, weekday=True)), theme_style=theme.Text.TITLE),
        ft.Text(t("{open} open today · {done} completed today", open=len(today_tasks) - done, done=done),
                theme_style=theme.Text.LABEL, color=ft.Colors.ON_SURFACE_VARIANT),
    ])


@ft.component
def HomeScreen():
    t = use_translation()
    run_action, _ = use_feedback()
    state = ft.use_context(StateContext)
    compact = ft.use_context(CompactContext)
    page = ft.context.page
    query, set_query = ft.use_state("")

    async def retry_day():
        await run_action(state.refresh_day(), "Couldn't roll tasks forward. Please try again.")

    panels = [PeriodPanel(p, [t for t in state.board_tasks if period_for(t, state.today) == p and matches(t, query)
                             and (p != "Today" or state.settings.show_completed_today or t.status != "done")],
                          state.today, bool(query.strip()), filter_key=query, key=p) for p in PERIODS]
    search = ft.TextField(key="board-search", hint_text=t("Filter tasks or tags…"),
        prefix_icon=ft.Icons.SEARCH, value=query, dense=True, text_size=theme.FONT_BODY,
        on_change=lambda e: set_query(e.control.value),
        width=None if compact else theme.SEARCH_WIDTH)
    if state.status == "loading":
        body = LoadingState("Opening your workspace…")
    elif state.status == "error":
        body = ErrorState("Your local tasks couldn't be loaded. If another desktop window is open, close it and retry.", state.load)
    else:
        warnings = []
        if state.rollover_error:
            warnings.append(ft.Row(controls=[
                ft.Text(t(state.rollover_error), expand=True, color=ft.Colors.ERROR),
                ft.TextButton(t("Retry"), on_click=retry_day),
            ]))
        board = ft.Tabs(length=3, selected_index=1, expand=True, content=ft.Column(expand=True, spacing=0, controls=[
            ft.TabBar(tabs=[ft.Tab(label=t(p)) for p in PERIODS]),
            ft.TabBarView(expand=True, controls=panels),
        ])) if compact else ft.Row(expand=True, spacing=theme.Space.M,
                                  vertical_alignment=ft.CrossAxisAlignment.STRETCH, controls=panels)
        toolbar = ft.Column(tight=True, horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                            controls=[BoardHeader(), search]) if compact else ft.Row(controls=[
                                ft.Container(expand=True, content=BoardHeader()), search])
        body = ft.Column(expand=True, spacing=theme.Space.M,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[toolbar, ft.Container(content=ft.Column(tight=True, spacing=theme.Space.S, controls=warnings))
                      if warnings else ft.Container(), board])
    return Screen("Dayboard", body, tab="/", primary=PrimaryAction(
        "New task", ft.Icons.ADD, lambda: page.navigate("/tasks/new")))
