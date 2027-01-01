"""Per-app translation context and locale-aware display formatting."""
from dataclasses import dataclass
from datetime import date, datetime
import flet as ft
from translations import MESSAGES

LANGUAGES = {"en": "English", "ru": "Русский", "kk": "Қазақша"}
MONTHS = {
    "en": "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(),
    "ru": "янв фев мар апр мая июн июл авг сен окт ноя дек".split(),
    "kk": "қаң ақп нау сәу мам мау шіл там қыр қаз қар жел".split(),
}
WEEKDAYS = {
    "en": "Mon Tue Wed Thu Fri Sat Sun".split(),
    "ru": "пн вт ср чт пт сб вс".split(),
    "kk": "дс сс ср бс жм сб жс".split(),
}


@dataclass(frozen=True)
class Translator:
    language: str = "en"

    def __call__(self, message, **values):
        if message is None:
            return None
        pair = MESSAGES.get(message)
        text = pair[0 if self.language == "ru" else 1] if pair and self.language != "en" else message
        return text.format(**values) if values else text

    def tab_label(self, message):
        # Six destinations need short labels on narrow screens; tooltips stay full.
        short = {
            "ru": {"Backup": "Копии", "Settings": "Опции"},
            "kk": {"Tasks": "Істер", "Goals": "Мақсат", "Summary": "Есеп",
                   "Backup": "Көшірме", "Settings": "Баптау"},
        }
        return short.get(self.language, {}).get(message, self(message))

    def date(self, value, weekday=False):
        if not value:
            return "—"
        try:
            day = date.fromisoformat(value[:10]) if isinstance(value, str) else value
            label = f"{day.day} {MONTHS[self.language][day.month - 1]} {day.year}"
            return f"{WEEKDAYS[self.language][day.weekday()]}, {label}" if weekday else label
        except (ValueError, TypeError, AttributeError):
            return str(value)

    def timestamp(self, value):
        if not value:
            return "—"
        try:
            dt = datetime.fromisoformat(value) if isinstance(value, str) else value
            dt = dt.astimezone()
            return f"{self.date(dt)} · {dt:%H:%M:%S}"
        except (ValueError, TypeError, AttributeError):
            return "—"

    def duration(self, seconds):
        if seconds is None:
            return "—"
        if 0 < seconds < 1:
            return self("< 1 s")
        seconds = max(0, int(seconds))
        days, remaining = divmod(seconds, 86400)
        hours, remaining = divmod(remaining, 3600)
        minutes, seconds = divmod(remaining, 60)
        parts = [(days, "d"), (hours, "h"), (minutes, "m"), (seconds, "s")]
        return " ".join(f"{number} {self(unit)}" for number, unit in parts if number) or self("0 s")


TranslationContext = ft.create_context(Translator())


def use_translation():
    return ft.use_context(TranslationContext)
