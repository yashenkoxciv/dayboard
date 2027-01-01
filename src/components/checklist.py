"""Optional task checklists: draft editing and persisted completion."""
from dataclasses import replace
import flet as ft
import theme
from models import ChecklistItem
from state import StateContext
from components.feedback import use_feedback
from i18n import use_translation


@ft.component
def ChecklistDraftRow(item, index, items, on_change, disabled):
    t = use_translation()

    def change_title(e):
        on_change([replace(row, title=e.control.value) if i == index else row for i, row in enumerate(items)])

    def toggle(e):
        on_change([replace(row, done=e.control.value) if i == index else row for i, row in enumerate(items)])

    return ft.Row(controls=[
        ft.Checkbox(value=item.done, on_change=toggle, disabled=disabled, tooltip=t("Checklist item done")),
        ft.TextField(value=item.title, label=t("Item"), expand=True, disabled=disabled, on_change=change_title),
        ft.TextButton(t("Remove"), disabled=disabled,
            on_click=lambda: on_change([row for i, row in enumerate(items) if i != index])),
    ])


@ft.component
def ChecklistDraftEditor(items, on_change, disabled=False, error=None):
    t = use_translation()
    return ft.Column(tight=True, spacing=theme.Space.M,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
            ft.Text(t("Checklist (optional)"), theme_style=theme.Text.TITLE),
            ft.Text(t("Completing every item completes the task. Unchecking an item reopens it."),
                color=ft.Colors.ON_SURFACE_VARIANT),
            *[ChecklistDraftRow(item, index, items, on_change, disabled, key=str(index))
                for index, item in enumerate(items)],
            *([ft.Text(t(error), color=ft.Colors.ERROR)] if error else []),
            ft.Row(controls=[ft.OutlinedButton(t("Add checklist item"), disabled=disabled,
                on_click=lambda: on_change([*items, ChecklistItem("")]))]),
        ])


@ft.component
def SavedChecklistRow(item, index, task, busy, save):
    t = use_translation()

    async def toggle(e):
        await save([replace(row, done=e.control.value) if i == index else row
            for i, row in enumerate(task.checklist)])

    async def remove():
        await save([row for i, row in enumerate(task.checklist) if i != index])

    return ft.Row(controls=[
        ft.Checkbox(value=item.done, on_change=toggle, disabled=busy, tooltip=t("Checklist item done")),
        ft.Text(item.title, expand=True, color=ft.Colors.ON_SURFACE_VARIANT if item.done else ft.Colors.ON_SURFACE),
        ft.TextButton(t("Remove"), on_click=remove, disabled=busy),
    ])


@ft.component
def TaskChecklist(task):
    t = use_translation()
    run_action, _ = use_feedback()
    state = ft.use_context(StateContext)
    title, set_title = ft.use_state("")
    busy, set_busy = ft.use_state(False)
    done = sum(item.done for item in task.checklist)

    async def save(items):
        if busy:
            return False
        set_busy(True)
        ok, _ = await run_action(state.save_checklist(task.id, items), "Couldn't save the checklist.")
        set_busy(False)
        return ok

    async def add():
        if title.strip() and await save([*task.checklist, ChecklistItem(title.strip())]):
            set_title("")

    return ft.Container(padding=theme.Space.XL, bgcolor=ft.Colors.SURFACE,
        border=ft.Border.all(theme.BORDER_WIDTH, ft.Colors.OUTLINE_VARIANT),
        border_radius=theme.Radius.L,
        content=ft.Column(tight=True, spacing=theme.Space.M,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                ft.Text(t("Checklist · {done}/{total}", done=done, total=len(task.checklist)) if task.checklist else t("Checklist (optional)"),
                    theme_style=theme.Text.TITLE),
                ft.Text(t("All items done → task done. Uncheck an item to reopen. Mark done also checks all items."),
                    color=ft.Colors.ON_SURFACE_VARIANT),
                *[SavedChecklistRow(item, index, task, busy, save, key=str(index))
                    for index, item in enumerate(task.checklist)],
                ft.Row(controls=[
                    ft.TextField(label=t("New checklist item"), key="checklist-new-item", value=title,
                        expand=True, disabled=busy, on_change=lambda e: set_title(e.control.value), on_submit=add),
                    ft.OutlinedButton(t("Add item"), key="checklist-add", on_click=add, disabled=busy or not title.strip()),
                ]),
            ]))
