"""User-reviewed local imports; no background agent server or direct database edits."""
from dataclasses import replace
import flet as ft
import theme
from agent_import import InvalidAgentBundle, parse_bundle
from agent_models import AgentDraft
from components.feedback import use_feedback
from components.screen import Screen
from components.states import LoadingState, ErrorState
from i18n import use_translation
from state import StateContext


@ft.component
def AgentReview(bundle):
    t = use_translation()
    return ft.Container(padding=theme.Space.XL, bgcolor=ft.Colors.SURFACE,
        border=ft.Border.all(theme.BORDER_WIDTH, ft.Colors.OUTLINE_VARIANT),
        content=ft.Column(tight=True, spacing=theme.Space.M, controls=[
            ft.Text(t("Review before creating"), theme_style=theme.Text.TITLE),
            ft.Text(t("{goals} goals · {tasks} tasks", goals=len(bundle.goals), tasks=len(bundle.tasks))),
            ft.Text(f"{bundle.source} · {bundle.import_id}", selectable=True),
            *[ft.Text(t("Goal: {title}", title=goal.title)) for goal in bundle.goals[:10]],
            *[ft.Text(t("Task: {title} · {period} · {items} checklist items", title=task.title,
                period=t("Tomorrow" if task.period == "tomorrow" else "Today"), items=len(task.checklist)))
                for task in bundle.tasks[:20]],
            ft.Text(t("Preview lists up to 10 goals and 20 tasks. Review the JSON for all fields and links."),
                color=ft.Colors.ON_SURFACE_VARIANT),
        ]))


@ft.component
def AgentImportScreen():
    t = use_translation()
    state = ft.use_context(StateContext)
    run_action, _ = use_feedback()
    draft, set_draft = ft.use_state(AgentDraft)
    preview, set_preview = ft.use_state(None)
    error, set_error = ft.use_state("")
    receipt, set_receipt = ft.use_state("")
    busy, set_busy = ft.use_state(False)

    def edit(value):
        set_draft(lambda current: replace(current, text=value))
        set_preview(None)
        set_error("")
        set_receipt("")

    def review(raw=None):
        try:
            bundle = parse_bundle(draft.text if raw is None else raw)
            set_preview(bundle)
            set_error("")
            return True
        except InvalidAgentBundle as exc:
            set_preview(None)
            set_error(str(exc))
            return False

    async def pick():
        set_busy(True)
        ok, raw = await run_action(state.pick_agent_bundle(), "Couldn't open this JSON file.")
        if ok and raw is not None and review(raw):
            set_draft(AgentDraft(raw.decode("utf-8-sig")))
            set_receipt("")
        set_busy(False)

    async def commit():
        try:
            return await state.import_agent_bundle(draft.text)
        except InvalidAgentBundle as exc:
            set_error(str(exc))
            return None

    async def apply():
        set_busy(True)
        ok, result = await run_action(commit(), "Couldn't import agent work. Retry the same import_id safely.")
        if ok and result:
            set_receipt(result)
            set_preview(None)
            set_error("")
        set_busy(False)

    async def save_receipt():
        await run_action(state.save_agent_receipt(receipt))

    if state.status != "ready":
        body = LoadingState() if state.status == "loading" else ErrorState("Couldn't load your tasks.", state.load)
    else:
        body = ft.Container(expand=True, max_width=theme.FORM_WIDTH, content=ft.Column(expand=True,
            scroll=ft.ScrollMode.AUTO, spacing=theme.Space.L,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                ft.Text(t("Agent integrations"), theme_style=theme.Text.HEADLINE),
                ft.Text(t("Open or paste a dayboard-agent JSON bundle. Review it, then explicitly create the records. Existing tasks are never overwritten.")),
                ft.Text(t("Protocol, schema, and examples: docs/AGENT_INTEGRATION.md"), selectable=True,
                    color=ft.Colors.ON_SURFACE_VARIANT),
                ft.OutlinedButton(t("Open agent JSON"), on_click=pick, disabled=busy),
                ft.TextField(key="agent-json", label=t("Agent JSON"), value=draft.text,
                    multiline=True, min_lines=4, max_lines=8, disabled=busy,
                    on_change=lambda e: edit(e.control.value)),
                ft.OutlinedButton(t("Validate and review"), on_click=lambda: review(), disabled=busy or not draft.text.strip()),
                *([ft.Text(t("Invalid agent bundle: {detail}", detail=error), color=ft.Colors.ERROR, selectable=True)] if error else []),
                *([AgentReview(preview), ft.FilledButton(t("Create goals and tasks"), on_click=apply, disabled=busy)] if preview else []),
                *([ft.ProgressBar()] if busy else []),
                *([ft.Text(t("Import receipt"), theme_style=theme.Text.TITLE),
                    ft.Text(t("Keep this receipt for the agent. created=false means this bundle was already imported.")),
                    ft.TextField(value=receipt, read_only=True, multiline=True, min_lines=4, max_lines=8),
                    ft.OutlinedButton(t("Save import receipt"), on_click=save_receipt, disabled=busy)] if receipt else []),
            ]))
    return Screen("Agent integrations", body)
