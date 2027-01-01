"""Native save/open dialogs with byte-based browser support."""
from datetime import date
import flet as ft
from i18n import Translator


class Backups:
    def __init__(self):
        self.picker = ft.FilePicker()

    async def save(self, data: bytes, language="en", receipt=False):
        return await self.picker.save_file(
            dialog_title=Translator(language)("Save import receipt" if receipt else "Export Dayboard backup"),
            file_name=f"dayboard-{'receipt-' if receipt else ''}{date.today().isoformat()}.json",
            file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=["json"], src_bytes=data,
        )

    async def pick(self, language="en", agent=False) -> bytes | None:
        files = await self.picker.pick_files(
            dialog_title=Translator(language)("Open agent JSON" if agent else "Import Dayboard backup"),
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
                return stream.read(1_048_577) if agent else stream.read()
        raise ValueError("The selected backup could not be read.")
