"""Summary metrics and completed-task context; no changes to task records."""
import flet as ft
import theme
from i18n import use_translation
from state import StateContext
from components.task_timing import TimeDistribution, REASONS
from task_history import STATUSES, task_timing, history_for


@ft.component
def Metric(label, value):
    t = use_translation()
    return ft.Container(padding=theme.Space.L, bgcolor=ft.Colors.SURFACE,
        border=ft.Border.all(theme.BORDER_WIDTH, ft.Colors.OUTLINE_VARIANT),
        content=ft.Column(tight=True, spacing=theme.Space.S, controls=[
            ft.Text(value, theme_style=theme.Text.HEADLINE, color=ft.Colors.PRIMARY),
            ft.Text(t(label), color=ft.Colors.ON_SURFACE_VARIANT),
        ]))


@ft.component
def SummaryTotals(tasks):
    t = use_translation()
    state = ft.use_context(StateContext)
    timings = [task_timing(task, state.created.get(task.id)) for task in tasks]
    seconds = {status: sum(item.seconds[status] for item in timings) for status in STATUSES}
    known = {status for item in timings for status in item.known}
    leads = [item.lead_seconds for item in timings if item.lead_seconds is not None]
    partial = sum(not item.complete for item in timings)
    methods = [history_for(task)[-1].reason if history_for(task) else "legacy" for task in tasks]
    return ft.Column(tight=True, spacing=theme.Space.L,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
            ft.Row(wrap=True, spacing=theme.Space.M, run_spacing=theme.Space.M, controls=[
                Metric("Completed tasks", str(len(tasks))),
                Metric("Average creation → completion", t.duration(sum(leads) / len(leads) if leads else None)),
                Metric("Recorded reopenings", str(sum(item.reopens for item in timings))),
                Metric("Tasks with checklists", str(sum(bool(task.checklist) for task in tasks))),
            ]),
            ft.Text(t("Completion method: {manual} manual · {checklist} checklist · {unknown} unknown",
                manual=methods.count("manual"), checklist=methods.count("checklist"),
                unknown=sum(method not in ("manual", "checklist") for method in methods))),
            ft.Text(t("Time in each status"), theme_style=theme.Text.TITLE),
            TimeDistribution(seconds, known),
            ft.Text(t("Elapsed calendar time across the selected completed tasks, including time while the app was closed. Not effort or Pomodoro time. Final Done stops the clock; previous Done intervals count if a task was reopened."),
                color=ft.Colors.ON_SURFACE_VARIANT),
            *([ft.Text(t("{count} tasks have partial history. Totals include only recorded intervals; earlier transitions cannot be recovered.", count=partial),
                color=ft.Colors.ON_SURFACE_VARIANT)] if partial else []),
        ])


@ft.component
def CompletedTaskReport(task):
    t = use_translation()
    state = ft.use_context(StateContext)
    page = ft.context.page
    timing = task_timing(task, state.created.get(task.id))
    events = history_for(task)
    goal = state.goal(task.goal_id)
    return ft.Container(padding=theme.Space.L, bgcolor=ft.Colors.SURFACE,
        border=ft.Border.all(theme.BORDER_WIDTH, ft.Colors.OUTLINE_VARIANT),
        content=ft.Column(tight=True, spacing=theme.Space.M,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                ft.TextButton(task.title, style=ft.ButtonStyle(alignment=ft.Alignment.CENTER_LEFT),
                    on_click=lambda: page.navigate(f"/tasks/{task.id}")),
                *([ft.Text(t("Goal: {title}", title=goal.title), color=ft.Colors.PRIMARY)] if goal else []),
                ft.Text(t("Completed · {date}", date=t.timestamp(task.status_changed))),
                ft.Text(t(REASONS.get(events[-1].reason, "Last known status (older task)")) if events else t("Unknown"),
                    color=ft.Colors.ON_SURFACE_VARIANT),
                ft.Text(t("Creation to completion: {time}", time=t.duration(timing.lead_seconds))),
                ft.Row(wrap=True, spacing=theme.Space.XL, controls=[ft.Text(t("{status}: {time}",
                    status=t({"new": "New", "ongoing": "Ongoing", "done": "Done"}[status]),
                    time=t.duration(timing.seconds[status] if status in timing.known else None))) for status in STATUSES]),
                ft.Text(t("Recorded reopenings: {count}", count=timing.reopens)),
                *([ft.Text(t("Checklist {done}/{total}", done=sum(item.done for item in task.checklist), total=len(task.checklist))),
                    *[ft.Text(t("✓ {item}" if item.done else "○ {item}", item=item.title)) for item in task.checklist]] if task.checklist else []),
                *([ft.Text(t("Description"), theme_style=theme.Text.TITLE), ft.Text(task.description, selectable=True)] if task.description else []),
                *([ft.Text(t("Notes"), theme_style=theme.Text.TITLE), ft.Text(task.notes, selectable=True)] if task.notes else []),
            ]))
