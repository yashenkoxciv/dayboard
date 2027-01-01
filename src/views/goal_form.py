"""Create or edit a goal, optionally creating its first tasks in one save."""
from dataclasses import replace
import flet as ft
import theme
from models import GoalDraft
from goals import validate_goal
from state import StateContext
from components.screen import Screen
from components.states import LoadingState, ErrorState, EmptyState
from components.feedback import use_feedback
from i18n import use_translation


@ft.component
def GoalFormScreen():
    state = ft.use_context(StateContext)
    goal_id = ft.use_route_params().get("goal_id")
    goal = state.goal(goal_id)
    if state.status == "loading":
        return Screen("Goal", LoadingState(), modal=True)
    if state.status == "error":
        return Screen("Goal", ErrorState("Couldn't load goals.", state.load), modal=True)
    if goal_id and not goal:
        return Screen("Goal not found", EmptyState(ft.Icons.SEARCH, "Goal not found", "Return to Goals."))
    return GoalEditor(goal, key=goal_id or "new-goal")


@ft.component
def GoalEditor(goal):
    t = use_translation()
    run_action, _ = use_feedback()
    state = ft.use_context(StateContext)
    page = ft.context.page
    draft, set_draft = ft.use_state(lambda: GoalDraft(goal.title, goal.description) if goal else GoalDraft())
    submitted, set_submitted = ft.use_state(False)
    saving, set_saving = ft.use_state(False)
    errors = validate_goal(draft) if submitted else {}
    back = f"/goals/{goal.id}" if goal else "/goals"

    def edit(**changes):
        set_draft(lambda previous: replace(previous, **changes))

    async def save():
        if saving:
            return
        set_submitted(True)
        if validate_goal(draft):
            return
        set_saving(True)
        ok, saved = await run_action(state.save_goal(draft, goal.id if goal else None),
            "Couldn't save this goal. Your draft is still here.")
        set_saving(False)
        if ok:
            page.navigate(f"/goals/{saved.id}")

    body = ft.Container(expand=True, max_width=theme.FORM_WIDTH,
        content=ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=theme.Space.L,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                ft.Text(t("Goal properties" if goal else "New goal"), theme_style=theme.Text.HEADLINE),
                ft.Text(t("Keep it lightweight: a title, optional context, and the tasks that get you there."),
                    color=ft.Colors.ON_SURFACE_VARIANT),
                ft.TextField(label=t("Title"), key="goal-title", value=draft.title, autofocus=True,
                    disabled=saving, error=t(errors.get("title")), on_submit=save,
                    on_change=lambda e: edit(title=e.control.value)),
                ft.TextField(label=t("Description (optional)"), value=draft.description, multiline=True,
                    min_lines=theme.DESCRIPTION_LINES, disabled=saving,
                    on_change=lambda e: edit(description=e.control.value)),
                ft.TextField(label=t("Add new tasks (optional)"), key="goal-new-tasks", value=draft.tasks,
                    multiline=True, min_lines=theme.DESCRIPTION_LINES, disabled=saving,
                    helper=t("One task title per line. Tasks start in Today with the personal tag. Existing tasks can be linked after saving."),
                    error=t(errors.get("tasks")), on_change=lambda e: edit(tasks=e.control.value)),
                ft.Row(wrap=True, controls=[
                    ft.FilledButton(t("Saving…" if saving else "Save goal" if goal else "Create goal"),
                        key="save-goal", on_click=save, disabled=saving),
                    ft.TextButton(t("Cancel"), on_click=lambda: page.navigate(back), disabled=saving),
                ]),
            ]))
    return Screen("Edit goal" if goal else "New goal", body, modal=True)
