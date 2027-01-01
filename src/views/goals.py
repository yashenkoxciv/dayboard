"""Optional lightweight goals and live task progress."""
import flet as ft
import theme
from i18n import use_translation
from goals import goal_progress
from state import StateContext
from components.screen import Screen, PrimaryAction
from components.states import LoadingState, ErrorState, EmptyState
from components.pagination import use_pagination


@ft.component
def GoalCard(goal):
    t = use_translation()
    state = ft.use_context(StateContext)
    page = ft.context.page
    tasks = state.tasks_for_goal(goal.id)
    done, total, achieved = goal_progress(tasks)
    return ft.Container(padding=theme.Space.XL, bgcolor=ft.Colors.SURFACE,
        border=ft.Border.all(theme.BORDER_WIDTH, ft.Colors.OUTLINE_VARIANT),
        border_radius=theme.Radius.L, on_click=lambda: page.navigate(f"/goals/{goal.id}"),
        content=ft.Column(tight=True, spacing=theme.Space.M,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                ft.Row(controls=[ft.Icon(ft.Icons.FLAG, size=theme.ICON_SIZE, color=ft.Colors.PRIMARY),
                    ft.Text(goal.title, theme_style=theme.Text.TITLE, expand=True),
                    ft.Text(t("Achieved" if achieved else "Open"), color=ft.Colors.PRIMARY)]),
                *([ft.Text(goal.description, max_lines=2, overflow=ft.TextOverflow.ELLIPSIS,
                    color=ft.Colors.ON_SURFACE_VARIANT)] if goal.description else []),
                ft.ProgressBar(value=done / total if total else 0),
                ft.Text(t("{done} of {total} tasks done", done=done, total=total) if total else t("No tasks yet · add or link tasks to begin"),
                    color=ft.Colors.ON_SURFACE_VARIANT),
            ]))


@ft.component
def GoalsScreen():
    t = use_translation()
    state = ft.use_context(StateContext)
    page = ft.context.page
    visible, pagination = use_pagination(state.goals, "goals")
    if state.status == "loading":
        body = LoadingState()
    elif state.status == "error":
        body = ErrorState("Couldn't load your goals.", state.load)
    elif not state.goals:
        body = EmptyState(ft.Icons.FLAG, "No goals yet",
            "Goals are optional. Create one with tasks, or link existing tasks later. Your task board works either way.")
    else:
        body = ft.Column(expand=True, spacing=theme.Space.L, controls=[
            ft.Text(t("Goals"), theme_style=theme.Text.HEADLINE),
            ft.Text(t("Achieved automatically when every linked task is done. Goals without tasks stay open."),
                color=ft.Colors.ON_SURFACE_VARIANT),
            pagination,
            ft.ListView(expand=True, spacing=theme.Space.M,
                controls=[GoalCard(goal, key=goal.id) for goal in visible]),
        ])
    return Screen("Goals", body, tab="/goals",
        primary=PrimaryAction("New goal", ft.Icons.FLAG, lambda: page.navigate("/goals/new")))
