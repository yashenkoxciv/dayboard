"""A bounded, independently scrolling day column."""
from datetime import timedelta
import flet as ft
import theme
from components.task_card import TaskCard
from components.screen import CompactContext
from models import Task
from tasks import date_label

EMPTY = {
    "Yesterday": ("A clean slate behind you", "Tasks completed yesterday will appear here."),
    "Today": ("What matters today?", "Create a task to give your day a little direction."),
    "Tomorrow": ("Leave room for tomorrow", "Move a task here when today is full."),
}


@ft.component
def PeriodPanel(period: str, tasks: list[Task], today, filtering: bool = False):
    compact = ft.use_context(CompactContext)
    focus = period == "Today"
    day = today + timedelta(days={"Yesterday": -1, "Today": 0, "Tomorrow": 1}[period])
    empty_title, empty_message = EMPTY[period]
    ordered = sorted(tasks, key=lambda t: ({"ongoing": 0, "new": 1, "done": 2}.get(t.status, 3), t.title.casefold()))
    if ordered:
        content = ft.ListView(expand=True, spacing=theme.Space.M,
                              controls=[TaskCard(t, key=t.id) for t in ordered])
    else:
        content = ft.Container(expand=True, alignment=ft.Alignment.TOP_CENTER,
            padding=ft.Padding.symmetric(vertical=theme.Space.XXL),
            content=ft.Column(tight=True, spacing=theme.Space.M,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER, controls=[
                    ft.Icon(ft.Icons.SEARCH if filtering else ft.Icons.CHECK_CIRCLE if period == "Yesterday" else ft.Icons.ADD_TASK,
                            color=ft.Colors.OUTLINE, size=theme.EMPTY_PADDING),
                    ft.Text("No matching tasks" if filtering else empty_title,
                            theme_style=theme.Text.TITLE, color=ft.Colors.ON_SURFACE,
                            text_align=ft.TextAlign.CENTER),
                    ft.Text("Try another title or tag." if filtering else empty_message,
                            color=ft.Colors.ON_SURFACE_VARIANT, text_align=ft.TextAlign.CENTER),
                ]))
    return ft.Container(expand=True, padding=theme.Space.L,
        bgcolor=ft.Colors.SURFACE_CONTAINER_LOW, border_radius=theme.Radius.L,
        border=ft.Border.all(theme.BORDER_WIDTH,
            ft.Colors.PRIMARY if focus else ft.Colors.with_opacity(0.15, ft.Colors.OUTLINE)),
        content=ft.Column(expand=True, spacing=theme.Space.L,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                ft.Row(controls=[
                    ft.Column(expand=True, tight=True, spacing=theme.Space.XS, controls=[
                        ft.Text(period, theme_style=theme.Text.TITLE, weight=ft.FontWeight.BOLD,
                                color=ft.Colors.PRIMARY if focus else ft.Colors.ON_SURFACE),
                        ft.Text(date_label(day), theme_style=theme.Text.LABEL,
                                color=ft.Colors.ON_SURFACE_VARIANT),
                    ]),
                    ft.Container(padding=theme.Space.S, border_radius=theme.Radius.S,
                        bgcolor=ft.Colors.PRIMARY_CONTAINER if focus else ft.Colors.SURFACE_CONTAINER_HIGH,
                        content=ft.Text(str(len(tasks)), weight=ft.FontWeight.BOLD,
                            color=ft.Colors.ON_PRIMARY_CONTAINER if focus else ft.Colors.ON_SURFACE)),
                ]),
                content,
                ft.Text({"Yesterday": "COMPLETED YESTERDAY", "Today": "YOUR FOCUS, RIGHT NOW",
                         "Tomorrow": "A LITTLE BREATHING ROOM"}[period],
                        visible=not compact, theme_style=theme.Text.LABEL, color=ft.Colors.ON_SURFACE_VARIANT),
            ]))
