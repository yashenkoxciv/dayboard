"""The three-day personal task board."""
import flet as ft
import theme
from state import StateContext
from tasks import PERIODS, period_for, matches
from components.screen import Screen, PrimaryAction, CompactContext
from components.period_panel import PeriodPanel
from components.states import LoadingState, ErrorState
from components.feedback import run_action


@ft.component
def BoardHeader():
    state = ft.use_context(StateContext)
    compact = ft.use_context(CompactContext)
    today_tasks = [t for t in state.tasks if period_for(t, state.today) == "Today"]
    done = sum(t.status == "done" for t in today_tasks)
    return ft.Column(tight=True, spacing=theme.Space.S, controls=[
        ft.Text("Your daily focus." if compact else "A little focus. Real progress.",
                theme_style=theme.Text.TITLE if compact else theme.Text.HEADLINE,
                weight=ft.FontWeight.W_600),
        ft.Text(f"{len(today_tasks) - done} open today  ·  {done} completed" + ("" if compact else "  ·  One day at a time."),
                color=ft.Colors.ON_SURFACE_VARIANT),
        ft.ProgressBar(value=done / len(today_tasks) if today_tasks else 0,
                        color=ft.Colors.PRIMARY, border_radius=theme.Radius.S),
    ])


@ft.component
def HomeScreen():
    state = ft.use_context(StateContext)
    compact = ft.use_context(CompactContext)
    page = ft.context.page
    query, set_query = ft.use_state("")

    async def retry_day():
        await run_action(state.refresh_day(), "Couldn't roll tasks forward. Please try again.")

    panels = [PeriodPanel(p, [t for t in state.tasks if period_for(t, state.today) == p and matches(t, query)],
                          state.today, bool(query.strip()), key=p) for p in PERIODS]
    if state.status == "loading":
        body = LoadingState("Opening your workspace…")
    elif state.status == "error":
        body = ErrorState("Your local tasks couldn't be loaded. If another desktop window is open, close it and retry.", state.load)
    else:
        warnings = []
        if not state.durable:
            warnings.append(ft.TextButton("Browser storage · Keep a backup", on_click=lambda: page.navigate("/backup"))
                if compact else ft.Row(wrap=True, controls=[
                    ft.Text("Browser storage may be cleared. Keep a backup of important tasks.",
                            color=ft.Colors.ON_SURFACE_VARIANT),
                    ft.TextButton("Back up", on_click=lambda: page.navigate("/backup")),
                ]))
        if state.rollover_error:
            warnings.append(ft.Row(wrap=True, controls=[
                ft.Text(state.rollover_error, color=ft.Colors.ERROR),
                ft.TextButton("Retry", on_click=retry_day),
            ]))
        board = ft.Tabs(length=3, selected_index=1, expand=True, content=ft.Column(expand=True, controls=[
            ft.TabBar(tabs=[ft.Tab(label=p) for p in PERIODS]),
            ft.TabBarView(expand=True, controls=panels),
        ])) if compact else ft.Row(expand=True, spacing=theme.Space.L,
                                  vertical_alignment=ft.CrossAxisAlignment.STRETCH, controls=panels)
        body = ft.Column(expand=True, spacing=theme.Space.M if compact else theme.Space.L,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                ft.Container(height=theme.Space.XS), BoardHeader(), *warnings,
                ft.TextField(key="board-search", hint_text="Search tasks or tags…",
                             prefix_icon=ft.Icons.SEARCH, value=query, dense=True,
                             on_change=lambda e: set_query(e.control.value)),
                board,
                ft.Text("LOCAL WORKSPACE  ·  Saved on this device  ·  Unfinished tasks roll forward automatically",
                        visible=not compact, theme_style=theme.Text.LABEL, color=ft.Colors.ON_SURFACE_VARIANT),
                ft.Container(height=theme.Space.XS),
            ])
    return Screen("Dayboard", body, tab="/", primary=PrimaryAction(
        "New task", ft.Icons.ADD, lambda: page.navigate("/tasks/new")))
