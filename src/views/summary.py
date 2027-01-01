"""Completed-work summary with local date and optional goal filters."""
import flet as ft
import theme
from i18n import use_translation
from state import StateContext
from task_history import completed_in
from components.screen import Screen
from components.states import LoadingState, ErrorState
from components.summary import SummaryTotals, CompletedTaskReport
from components.pagination import use_pagination


@ft.component
def SummaryScreen():
    t = use_translation()
    state = ft.use_context(StateContext)
    period, set_period = ft.use_state("week")
    goal, set_goal = ft.use_state("__all")
    tag, set_tag = ft.use_state("__all")
    tags = sorted({value for task in state.tasks for value in task.tags})
    tasks = sorted([task for task in state.tasks if completed_in(task, state.today, period)
        and (goal == "__all" or (not task.goal_id if goal == "__none" else task.goal_id == goal))
        and (tag == "__all" or tag in task.tags)],
        key=lambda task: task.status_changed, reverse=True)
    visible, pagination = use_pagination(tasks, (period, goal, tag))
    if state.status == "loading":
        body = LoadingState()
    elif state.status == "error":
        body = ErrorState("Couldn't load your tasks.", state.load)
    else:
        body = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=theme.Space.L,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                ft.Text(t("Completed-work summary"), theme_style=theme.Text.HEADLINE),
                ft.Text(t("Currently completed tasks, filtered by their most recent completion date. Reopened tasks return here when completed again."),
                    color=ft.Colors.ON_SURFACE_VARIANT),
                ft.Dropdown(key="summary-period", label=t("Completed during"), value=period,
                    options=[ft.DropdownOption(key=key, text=t(label)) for key, label in
                        [("today", "Today"), ("week", "Last 7 days"), ("month", "Last 30 days"), ("all", "All time")]],
                    on_select=lambda e: set_period(e.control.value)),
                ft.Dropdown(key="summary-goal", label=t("Goal"), value=goal,
                    options=[ft.DropdownOption(key="__all", text=t("All goals and unassigned")),
                        ft.DropdownOption(key="__none", text=t("No goal")),
                        *[ft.DropdownOption(key=item.id, text=item.title) for item in state.goals]],
                    on_select=lambda e: set_goal(e.control.value)),
                ft.Dropdown(key="summary-tag", label=t("Tag"), value=tag,
                    options=[ft.DropdownOption(key="__all", text=t("All tags")),
                        *[ft.DropdownOption(key=value, text=value) for value in tags]],
                    on_select=lambda e: set_tag(e.control.value)),
                SummaryTotals(tasks),
                ft.Text(t("Completed tasks"), theme_style=theme.Text.TITLE),
                pagination,
                *([CompletedTaskReport(task, key=task.id) for task in visible] if tasks else [
                    ft.Container(padding=theme.Space.XL, content=ft.Column(tight=True,
                        spacing=theme.Space.M, controls=[
                            ft.Text(t("No completed tasks in this selection"), theme_style=theme.Text.TITLE),
                            ft.Text(t("Complete a task or choose another date range or goal."),
                                color=ft.Colors.ON_SURFACE_VARIANT),
                        ]))]),
                ft.Container(height=theme.Space.XL),
            ])
    return Screen("Summary", body, tab="/summary")
