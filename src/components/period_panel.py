"""Bordered day panes with compact headers and independently scrolling lists."""
from datetime import timedelta
import flet as ft
import theme
from components.task_card import TaskCard
from models import Task
from tasks import date_label

EMPTY = {
    "Yesterday": "Tasks completed yesterday appear here.",
    "Today": "Create a task to start planning today.",
    "Tomorrow": "Defer unfinished work to tomorrow.",
}


@ft.component
def PeriodPanel(period: str, tasks: list[Task], today, filtering: bool = False):
    focus = period == "Today"
    day = today + timedelta(days={"Yesterday": -1, "Today": 0, "Tomorrow": 1}[period])
    ordered = sorted(tasks, key=lambda t: ({"ongoing": 0, "new": 1, "done": 2}.get(t.status, 3), t.title.casefold()))
    if ordered:
        content = ft.ListView(expand=True, spacing=0,
                              controls=[TaskCard(t, key=t.id) for t in ordered])
    else:
        content = ft.Container(expand=True, padding=theme.Space.XL,
            content=ft.Column(tight=True, spacing=theme.Space.M, controls=[
                ft.Text("No matching tasks" if filtering else "No tasks", color=ft.Colors.ON_SURFACE_VARIANT),
                ft.Text("Try a different search." if filtering else EMPTY[period],
                        theme_style=theme.Text.LABEL, color=ft.Colors.ON_SURFACE_VARIANT),
            ]))
    return ft.Container(expand=True, bgcolor=ft.Colors.SURFACE,
        border=ft.Border.all(theme.BORDER_WIDTH, ft.Colors.OUTLINE_VARIANT),
        content=ft.Column(expand=True, spacing=0,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                ft.Container(padding=theme.Space.M,
                    bgcolor=ft.Colors.PRIMARY_CONTAINER if focus else ft.Colors.SURFACE_CONTAINER_LOW,
                    border=ft.Border.only(bottom=ft.BorderSide(theme.BORDER_WIDTH,
                        ft.Colors.PRIMARY if focus else ft.Colors.OUTLINE_VARIANT)),
                    content=ft.Row(controls=[
                        ft.Text(period, expand=True, theme_style=theme.Text.TITLE,
                                color=ft.Colors.ON_PRIMARY_CONTAINER if focus else ft.Colors.ON_SURFACE),
                        ft.Text(date_label(day), theme_style=theme.Text.LABEL,
                                color=ft.Colors.ON_PRIMARY_CONTAINER if focus else ft.Colors.ON_SURFACE_VARIANT),
                    ])),
                content,
                ft.Container(padding=ft.Padding.symmetric(horizontal=theme.Space.M, vertical=theme.Space.S),
                    bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
                    border=ft.Border.only(top=ft.BorderSide(theme.BORDER_WIDTH, ft.Colors.OUTLINE_VARIANT)),
                    content=ft.Text(f"{len(tasks)} task{'s' if len(tasks) != 1 else ''} · "
                        f"{sum(t.status == 'done' for t in tasks)} completed", theme_style=theme.Text.LABEL,
                        color=ft.Colors.ON_SURFACE_VARIANT)),
            ]))
