"""One place for action error handling and transient feedback."""
import logging
import flet as ft
from backup import InvalidBackup

log = logging.getLogger(f"app.{__name__}")


def show_message(message: str):
    ft.context.page.show_dialog(ft.SnackBar(ft.Text(message)))


async def run_action(action, error="That didn't work. Please try again."):
    try:
        return True, await action
    except Exception as exc:
        log.exception("action failed")
        if isinstance(exc, InvalidBackup) or getattr(exc, "code", "") == "FB_ARCHIVE_INVALID":
            error = "That isn't a valid Dayboard backup. Nothing was imported."
        elif getattr(exc, "code", "") == "FB_STORAGE_EXHAUSTED":
            error = "Local storage is full. Export a backup to protect your tasks."
        show_message(error)
        return False, None
