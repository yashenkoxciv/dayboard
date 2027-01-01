"""Localized action error handling captured from the screen's language context."""
import logging
import flet as ft
from backup import InvalidBackup
from i18n import use_translation

log = logging.getLogger(f"app.{__name__}")


def use_feedback():
    t = use_translation()
    message, set_message = ft.use_state(None)
    ft.use_dialog(ft.SnackBar(ft.Text(t(message)), on_dismiss=lambda: set_message(None))
                  if message else None)

    def show_message(message):
        set_message(message)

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

    return run_action, show_message
