"""Shared new/edit task form, with a controlled immutable draft."""
from dataclasses import replace
import flet as ft
import theme
from models import Task
from tasks import draft_for, validate
from state import StateContext
from components.screen import Screen
from components.states import LoadingState, ErrorState, EmptyState
from components.feedback import use_feedback
from i18n import use_translation
from components.checklist import ChecklistDraftEditor


@ft.component
def TaskFormScreen():
    state = ft.use_context(StateContext)
    params = ft.use_route_params()
    task_id = params.get("id")
    goal_id = params.get("goal_id")
    task = state.task(task_id)
    if state.status == "loading":
        return Screen("Task", LoadingState(), modal=True)
    if state.status == "error":
        return Screen("Task", ErrorState("Couldn't load tasks.", state.load), modal=True)
    if task_id and not task:
        return Screen("Task not found", EmptyState(ft.Icons.SEARCH, "Task not found", "Return to the board to choose another task."))
    return TaskEditor(task, goal_id, key=task_id or goal_id or "new")


@ft.component
def TaskEditor(task: Task | None, goal_id=None):
    t = use_translation()
    run_action, _ = use_feedback()
    state = ft.use_context(StateContext)
    page = ft.context.page
    draft, set_draft = ft.use_state(lambda: draft_for(task, state.today) if task else
                                   replace(draft_for(None, state.today), period=state.settings.default_period, goal_id=goal_id))
    submitted, set_submitted = ft.use_state(False)
    saving, set_saving = ft.use_state(False)
    errors = validate(draft) if submitted else {}
    back = f"/tasks/{task.id}" if task else f"/goals/{goal_id}" if goal_id else "/"

    def edit(**fields):
        set_draft(lambda previous: replace(previous, **fields))

    async def save():
        if saving:
            return
        set_submitted(True)
        if validate(draft):
            return
        set_saving(True)
        ok, saved = await run_action(state.save_draft(draft, task.id if task else None), "Couldn't save your task. Your draft is still here.")
        set_saving(False)
        if ok:
            page.navigate(f"/tasks/{saved.id}" if task else back)

    body = ft.Container(max_width=theme.FORM_WIDTH, expand=True,
        content=ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=theme.Space.XL,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                ft.Container(height=theme.Space.S),
                ft.Text(t("New task" if not task else "Task properties"),
                        theme_style=theme.Text.HEADLINE),
                ft.Text(t("Enter a title and at least one tag. Tasks start as New unless their checklist is already complete."
                        if not task else "Goals and checklists are optional. Checklist changes can complete or reopen this task."),
                        color=ft.Colors.ON_SURFACE_VARIANT),
                FormFields(draft, errors, edit, save, bool(task and task.status == "done"), saving),
                ChecklistDraftEditor(draft.checklist, lambda items: edit(checklist=items), saving, errors.get("checklist")),
                ft.Row(wrap=True, controls=[
                    ft.FilledButton(t("Saving…" if saving else "Save changes" if task else "Create task"),
                                    key="save-task", icon=ft.Icons.CHECK_CIRCLE, on_click=save, disabled=saving),
                    ft.TextButton(t("Cancel"), disabled=saving,
                                  on_click=lambda: page.navigate(back)),
                ]),
                ft.Container(height=theme.Space.XL),
            ]))
    return Screen("Edit task" if task else "New task", body, modal=True)


@ft.component
def FormFields(draft, errors, edit, save, completed: bool, saving: bool):
    t = use_translation()
    state = ft.use_context(StateContext)
    return ft.Column(tight=True, spacing=theme.Space.L,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
            ft.TextField(key="task-title", label=t("Title"), value=draft.title, autofocus=True,
                         disabled=saving, error=t(errors.get("title")), on_submit=save,
                         on_change=lambda e: edit(title=e.control.value)),
            ft.TextField(key="task-tags", label=t("Tags"), value=draft.tags, disabled=saving,
                         hint_text=t("work, writing, personal"), helper=t("Separate tags with commas. Add at least one."),
                         error=t(errors.get("tags")), on_change=lambda e: edit(tags=e.control.value)),
            ft.Row(controls=[ft.Dropdown(key="task-period", label=t("Plan for"), value=draft.period,
                expand=True, disabled=saving, visible=not completed,
                options=[ft.DropdownOption(key="today", text=t("Today")), ft.DropdownOption(key="tomorrow", text=t("Tomorrow"))],
                on_select=lambda e: edit(period=e.control.value))]) if not completed else ft.Text(
                    t("Completed tasks stay on the day they were finished."), color=ft.Colors.ON_SURFACE_VARIANT),
            ft.Row(controls=[ft.Dropdown(label=t("Goal (optional)"), key="task-goal", expand=True,
                value=draft.goal_id or "", disabled=saving,
                options=[ft.DropdownOption(key="", text=t("No goal")),
                    *[ft.DropdownOption(key=goal.id, text=goal.title) for goal in state.goals]],
                on_select=lambda e: edit(goal_id=e.control.value or None))]),
            ft.TextField(key="task-description", label=t("Description"), value=draft.description,
                         multiline=True, min_lines=theme.DESCRIPTION_LINES, max_lines=theme.NOTES_LINES,
                         disabled=saving, on_change=lambda e: edit(description=e.control.value)),
            ft.TextField(key="task-notes", label=t("Notes"), value=draft.notes,
                         hint_text=t("Ideas, links, decisions, next steps…"), multiline=True,
                         min_lines=theme.NOTES_LINES, disabled=saving,
                         on_change=lambda e: edit(notes=e.control.value)),
        ])
