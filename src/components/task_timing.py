"""Elapsed status-time table and recorded transitions for task details."""
import asyncio
import flet as ft
import theme
from i18n import use_translation
from task_history import STATUSES, history_for, task_timing
from tasks import STATUSES as STATUS_LABELS

REASONS = {"manual": "Manual status change", "checklist": "Checklist completed or reopened",
           "created": "Task created", "legacy": "Last known status (older task)"}


@ft.component
def TimeDistribution(seconds, known):
    t = use_translation()
    total = sum(seconds.values())
    rows = []
    for status in STATUSES:
        value = seconds[status] if status in known else None
        share = f"{value / total:.0%}" if value is not None and total else "—"
        rows.append(ft.DataRow(cells=[ft.DataCell(ft.Text(t(STATUS_LABELS[status]))),
            ft.DataCell(ft.Text(t.duration(value))), ft.DataCell(ft.Text(share))]))
    return ft.Row(scroll=ft.ScrollMode.AUTO, controls=[ft.DataTable(
        columns=[ft.DataColumn(ft.Text(t("Status"))), ft.DataColumn(ft.Text(t("Recorded time"))),
                 ft.DataColumn(ft.Text(t("Share"), tooltip=t("Share of recorded time")))],
        rows=rows, column_spacing=theme.Space.XXL, horizontal_margin=theme.Space.M,
        data_row_min_height=theme.TOOLBAR_HEIGHT, data_row_max_height=theme.TOOLBAR_HEIGHT)])


@ft.component
def TaskTimingPanel(task, created):
    t = use_translation()
    tick, set_tick = ft.use_state(0)

    def watch():
        async def refresh():
            while True:
                await asyncio.sleep(30)
                set_tick(lambda previous: previous + 1)
        job = asyncio.create_task(refresh())
        return job.cancel

    ft.use_effect(watch, [])
    timing = task_timing(task, created)
    return ft.Container(padding=theme.Space.XL, bgcolor=ft.Colors.SURFACE,
        border=ft.Border.all(theme.BORDER_WIDTH, ft.Colors.OUTLINE_VARIANT),
        border_radius=theme.Radius.L,
        content=ft.Column(tight=True, spacing=theme.Space.L,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                ft.Text(t("Status timing"), theme_style=theme.Text.TITLE),
                ft.Text(t("Elapsed calendar time, not active work. Final Done stops the clock; Done time counts earlier completed periods before reopening."),
                    color=ft.Colors.ON_SURFACE_VARIANT),
                TimeDistribution(timing.seconds, timing.known),
                ft.Text(t("Creation to completion: {time}", time=t.duration(timing.lead_seconds))
                    if task.status == "done" else t("Task age: {time}", time=t.duration(timing.lead_seconds))),
                ft.Text(t("Recorded reopenings: {count}", count=timing.reopens)),
                ft.Text(t("Complete history" if timing.complete else "Partial history: earlier transitions were not recorded. Unknown time is shown as —."),
                    color=ft.Colors.ON_SURFACE_VARIANT),
                ft.Text(t("Status history"), theme_style=theme.Text.TITLE),
                *[ft.Column(tight=True, spacing=theme.Space.XS, controls=[
                    ft.Text(t("{status} · {date}", status=t(STATUS_LABELS.get(event.status, event.status)),
                        date=t.timestamp(event.at))),
                    ft.Text(t(REASONS.get(event.reason, "Manual status change")),
                        theme_style=theme.Text.LABEL, color=ft.Colors.ON_SURFACE_VARIANT),
                ], key=f"{i}-{event.at}") for i, event in enumerate(history_for(task))],
            ]))
