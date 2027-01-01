"""Native save/open dialogs with byte-based browser support."""
from datetime import date
import flet as ft
from i18n import Translator


class Backups:
    def __init__(self):
        self.picker = ft.FilePicker()

    async def save(self, data: bytes, language="en"):
        return await self.picker.save_file(
            dialog_title=Translator(language)("Export Dayboard backup"),
            file_name=f"dayboard-{date.today().isoformat()}.json",
            file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=["json"], src_bytes=data,
        )

    async def pick(self, language="en") -> bytes | None:
        files = await self.picker.pick_files(
            dialog_title=Translator(language)("Import Dayboard backup"),
            file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=["json"], allow_multiple=False, with_data=True,
        )
        if not files:
            return None
        selected = files[0]
        if selected.bytes is not None:
            return selected.bytes
        if selected.path:
            with open(selected.path, "rb") as stream:
                return stream.read()
        raise ValueError("The selected backup could not be read.")
