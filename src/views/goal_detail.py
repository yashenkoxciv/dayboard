"""Goal progress is derived from its linked tasks, never manually maintained."""
import flet as ft
import theme
from i18n import use_translation
from goals import goal_progress
from state import StateContext
from components.screen import Screen, PrimaryAction
from components.states import LoadingState, ErrorState, EmptyState
from components.goal_tasks import GoalTaskRow, LinkGoalTask
from components.pagination import use_pagination


@ft.component
def GoalDetailScreen():
    t = use_translation()
    state = ft.use_context(StateContext)
    page = ft.context.page
    goal_id = ft.use_route_params()["goal_id"]
    goal = state.goal(goal_id)
    primary = None
    linked = state.tasks_for_goal(goal_id)
    visible, pagination = use_pagination(linked, goal_id)
    if state.status == "loading":
        body = LoadingState()
    elif state.status == "error":
        body = ErrorState("Couldn't load goals.", state.load)
    elif not goal:
        body = EmptyState(ft.Icons.FLAG, "Goal not found", "Return to Goals to choose another goal.")
    else:
        done, total, achieved = goal_progress(linked)
        primary = PrimaryAction("Edit goal", ft.Icons.EDIT, lambda: page.navigate(f"/goals/{goal_id}/edit"))
        body = ft.Container(expand=True, max_width=theme.FORM_WIDTH,
            content=ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=theme.Space.L,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                    ft.Text(goal.title, theme_style=theme.Text.HEADLINE, selectable=True),
                    ft.Text(t("Achieved" if achieved else "Open"), color=ft.Colors.PRIMARY),
                    ft.ProgressBar(value=done / total if total else 0),
                    ft.Text(t("{done} of {total} tasks done", done=done, total=total) if total else t("No tasks yet. Add or link a task to begin."),
                        color=ft.Colors.ON_SURFACE_VARIANT),
                    *([ft.Text(goal.description, selectable=True)] if goal.description else []),
                    ft.Row(wrap=True, controls=[ft.FilledButton(t("New task in goal"), icon=ft.Icons.ADD,
                        on_click=lambda: page.navigate(f"/goals/{goal_id}/tasks/new"))]),
                    LinkGoalTask(goal),
                    ft.Text(t("Linked tasks"), theme_style=theme.Text.TITLE),
                    pagination,
                    *[GoalTaskRow(task, key=task.id) for task in visible],
                    ft.Text(t("All linked tasks done → goal achieved. Reopening a task reopens the goal. Unlinking keeps the task."),
                        color=ft.Colors.ON_SURFACE_VARIANT),
                ]))
    return Screen("Goal details", body, primary=primary)
