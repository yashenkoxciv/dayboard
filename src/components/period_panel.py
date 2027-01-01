"""Bordered day panes with compact headers and independently scrolling lists."""
from datetime import timedelta
import flet as ft
import theme
from components.task_card import TaskCard
from models import Task
from i18n import use_translation
from components.pagination import use_pagination
from components.feedback import use_feedback
from state import StateContext
from task_priority import priority_key

EMPTY = {
    "Yesterday": "Tasks completed yesterday appear here.",
    "Today": "Create a task to start planning today.",
    "Tomorrow": "Defer unfinished work to tomorrow.",
}


@ft.component
def PeriodPanel(period: str, tasks: list[Task], today, filtering: bool = False, filter_key=""):
    t = use_translation()
    state = ft.use_context(StateContext)
    run_action, _ = use_feedback()
    busy, set_busy = ft.use_state(False)
    reset, set_reset = ft.use_state(0)
    focus = period == "Today"
    day = today + timedelta(days={"Yesterday": -1, "Today": 0, "Tomorrow": 1}[period])
    ordered = sorted(tasks, key=priority_key)
    visible, pagination = use_pagination(ordered, (period, filter_key))

    async def reorder(e: ft.OnReorderEvent):
        old, new = e.old_index, e.new_index
        if old is None or new is None or old == new or busy:
            return
        if not (0 <= old < len(visible) and 0 <= new < len(visible)):
            return
        set_busy(True)
        ok, _ = await run_action(state.reorder_task(visible[old].id, visible[new].id, period, after=new > old),
                                "Couldn't save task priority. Please try again.")
        if not ok:
            # Reset the native drag preview to the last successfully saved order.
            set_reset(lambda value: value + 1)
        set_busy(False)

    if ordered:
        content = ft.ReorderableListView(key=f"priority-{period}-{reset}", expand=True, spacing=0, disabled=busy,
            show_default_drag_handles=False, on_reorder=reorder,
            controls=[TaskCard(task, reorderable=True, key=task.id) for task in visible])
    else:
        content = ft.Container(expand=True, padding=theme.Space.XL,
            content=ft.Column(tight=True, spacing=theme.Space.M, controls=[
                ft.Text(t("No matching tasks" if filtering else "No tasks"), color=ft.Colors.ON_SURFACE_VARIANT),
                ft.Text(t("Try a different search." if filtering else EMPTY[period]),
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
                        ft.Text(t(period), expand=True, theme_style=theme.Text.TITLE,
                                color=ft.Colors.ON_PRIMARY_CONTAINER if focus else ft.Colors.ON_SURFACE),
                        ft.Text(t.date(day, weekday=True), theme_style=theme.Text.LABEL,
                                color=ft.Colors.ON_PRIMARY_CONTAINER if focus else ft.Colors.ON_SURFACE_VARIANT),
                    ])),
                ft.Container(padding=ft.Padding.symmetric(horizontal=theme.Space.M, vertical=theme.Space.S),
                    content=ft.Text(t("Drag the handle to prioritize · highest first"),
                        theme_style=theme.Text.LABEL, color=ft.Colors.ON_SURFACE_VARIANT)),
                content,
                pagination,
                ft.Container(padding=ft.Padding.symmetric(horizontal=theme.Space.M, vertical=theme.Space.S),
                    bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
                    border=ft.Border.only(top=ft.BorderSide(theme.BORDER_WIDTH, ft.Colors.OUTLINE_VARIANT)),
                    content=ft.Text(t("{count} tasks · {done} completed", count=len(tasks),
                        done=sum(task.status == 'done' for task in tasks)), theme_style=theme.Text.LABEL,
                        color=ft.Colors.ON_SURFACE_VARIANT)),
            ]))
