"""Portable, non-destructive task backup and restore."""
import flet as ft
import theme
from state import StateContext
from components.screen import Screen
from components.states import LoadingState, ErrorState
from components.feedback import run_action


@ft.component
def BackupCard(title: str, message: str, button: str, icon, action, busy: bool):
    return ft.Container(padding=theme.Space.XL, border_radius=theme.Radius.L,
        bgcolor=ft.Colors.SURFACE,
        border=ft.Border.all(theme.BORDER_WIDTH, ft.Colors.OUTLINE_VARIANT),
        content=ft.Column(tight=True, spacing=theme.Space.L,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                ft.Text(title, theme_style=theme.Text.TITLE, color=ft.Colors.ON_SURFACE),
                ft.Text(message, color=ft.Colors.ON_SURFACE_VARIANT),
                ft.OutlinedButton(button, icon=icon, on_click=action, disabled=busy),
            ]))


@ft.component
def BackupScreen():
    state = ft.use_context(StateContext)
    busy, set_busy = ft.use_state(False)
    result, set_result = ft.use_state("")

    async def export():
        set_busy(True)
        set_result("")
        ok, path = await run_action(state.export_backup(), "Couldn't export your backup. Please try again.")
        if ok:
            set_result("Backup exported." if path else "Export dialog closed. If you confirmed the save, keep the downloaded JSON file safe.")
        set_busy(False)

    async def restore():
        set_busy(True)
        set_result("")
        ok, count = await run_action(state.import_backup(), "Couldn't import this backup. Your existing tasks have been kept.")
        if ok and count is not None:
            set_result(f"Imported {count} record{'s' if count != 1 else ''} (tasks and goals). Existing IDs were skipped; unfinished tasks were rolled into Today as needed.")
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
                    ft.Text("Backup & transfer", theme_style=theme.Text.HEADLINE),
                    ft.Text(f"{len(state.tasks)} tasks and {len(state.goals)} goals stored locally on this device. No account, no cloud sync.",
                            color=ft.Colors.ON_SURFACE_VARIANT),
                    BackupCard("Export workspace", "Export every goal, task, checklist, description, note, tag, link, and original timestamp in one versioned JSON backup. The file contains a complete encoded database archive.",
                               "Export JSON backup", ft.Icons.SAVE_AS, export, busy),
                    BackupCard("Import workspace", "Open a Dayboard JSON backup to add tasks and goals to this device. Existing records with the same ID stay unchanged, even if the backup is newer. Use a fresh workspace for an exact transfer.",
                               "Import JSON backup", ft.Icons.FILE_UPLOAD, restore, busy),
                    *([ft.ProgressBar()] if busy else []),
                    *([ft.Text(result, key="backup-result", color=ft.Colors.PRIMARY, selectable=True)] if result else []),
                    ft.Text("Keep a backup somewhere safe. Preview, installed apps, and other devices each have separate local storage. Backups contain your notes in recoverable form; they are not encrypted.",
                            color=ft.Colors.ON_SURFACE_VARIANT),
                    ft.Container(height=theme.Space.L),
                ]))
    return Screen("Backup & transfer", body, tab="/backup")
