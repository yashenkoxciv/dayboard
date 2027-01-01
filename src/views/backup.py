"""Portable, non-destructive task backup and restore."""
import flet as ft
import theme
from state import StateContext
from components.screen import Screen
from components.states import LoadingState, ErrorState
from components.feedback import use_feedback
from i18n import use_translation


@ft.component
def BackupCard(title: str, message: str, button: str, icon, action, busy: bool):
    t = use_translation()
    return ft.Container(padding=theme.Space.XL, border_radius=theme.Radius.L,
        bgcolor=ft.Colors.SURFACE,
        border=ft.Border.all(theme.BORDER_WIDTH, ft.Colors.OUTLINE_VARIANT),
        content=ft.Column(tight=True, spacing=theme.Space.L,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                ft.Text(t(title), theme_style=theme.Text.TITLE, color=ft.Colors.ON_SURFACE),
                ft.Text(t(message), color=ft.Colors.ON_SURFACE_VARIANT),
                ft.OutlinedButton(t(button), icon=icon, on_click=action, disabled=busy),
            ]))


@ft.component
def BackupScreen():
    t = use_translation()
    run_action, _ = use_feedback()
    state = ft.use_context(StateContext)
    page = ft.context.page
    busy, set_busy = ft.use_state(False)
    result, set_result = ft.use_state("")

    async def export():
        set_busy(True)
        set_result("")
        ok, path = await run_action(state.export_backup(), "Couldn't export your backup. Please try again.")
        if ok:
            set_result(t("Backup exported." if path else "Export dialog closed. If you confirmed the save, keep the downloaded JSON file safe."))
        set_busy(False)

    async def restore():
        set_busy(True)
        set_result("")
        ok, count = await run_action(state.import_backup(), "Couldn't import this backup. Your existing tasks have been kept.")
        if ok and count is not None:
            set_result(t("Imported {count} workspace records. Existing IDs were skipped; unfinished tasks were rolled into Today as needed.", count=count))
        set_busy(False)

    if state.status == "loading":
        body = LoadingState()
    elif state.status == "error":
        body = ErrorState("Your local database couldn't be opened.", state.load)
    else:
        body = ft.Container(expand=True, max_width=theme.FORM_WIDTH,
            content=ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=theme.Space.XL,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                    ft.Container(height=theme.Space.S),
                    ft.Text(t("Backup & transfer"), theme_style=theme.Text.HEADLINE),
                    ft.Text(t("{tasks} tasks and {goals} goals stored locally on this device. No account, no cloud sync.", tasks=len(state.tasks), goals=len(state.goals)),
                            color=ft.Colors.ON_SURFACE_VARIANT),
                    BackupCard("Export workspace", "Export every goal, task, checklist, status history, note, tag, link, and original timestamp in one JSON backup.",
                               "Export JSON backup", ft.Icons.SAVE_AS, export, busy),
                    BackupCard("Import workspace", "Open a Dayboard JSON backup to add tasks and goals to this device. Existing records with the same ID stay unchanged, even if the backup is newer. Use a fresh workspace for an exact transfer.",
                               "Import JSON backup", ft.Icons.FILE_UPLOAD, restore, busy),
                    BackupCard("Agent integrations", "Create goals and tasks from a validated agent JSON file. Review before importing; repeated import IDs do not create duplicates.",
                               "Open agent integrations", ft.Icons.FILE_UPLOAD, lambda: page.navigate("/backup/agents"), busy),
                    *([ft.ProgressBar()] if busy else []),
                    *([ft.Text(result, key="backup-result", color=ft.Colors.PRIMARY, selectable=True)] if result else []),
                    ft.Text(t("Keep a backup somewhere safe. Preview, installed apps, and other devices each have separate local storage. Backups contain your notes in recoverable form; they are not encrypted."),
                            color=ft.Colors.ON_SURFACE_VARIANT),
                    ft.Container(height=theme.Space.L),
                ]))
    return Screen("Backup & transfer", body, tab="/backup")
