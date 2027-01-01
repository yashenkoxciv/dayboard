"""Supported preference values and validation, independent of the UI."""
from dataclasses import asdict
from models import AppSettings

THEMES = {"light": "Light", "dark": "Dark", "system": "Follow system"}
PERIODS = {"today": "Today", "tomorrow": "Tomorrow"}
FOCUS_MINUTES = (15, 20, 25, 30, 45, 50, 60)
SHORT_MINUTES = (3, 5, 10, 15)
LONG_MINUTES = (10, 15, 20, 25, 30)


def validate_settings(settings: AppSettings):
    if settings.language not in ("en", "ru", "kk"):
        raise ValueError("Unsupported interface language.")
    if settings.theme_mode not in THEMES or settings.default_period not in PERIODS:
        raise ValueError("Unsupported appearance or default task day.")
    if type(settings.show_completed_today) is not bool:
        raise ValueError("The completed-task setting must be on or off.")
    for value, allowed in ((settings.focus_minutes, FOCUS_MINUTES),
                           (settings.short_break_minutes, SHORT_MINUTES),
                           (settings.long_break_minutes, LONG_MINUTES)):
        if type(value) is not int or value not in allowed:
            raise ValueError("Choose one of the supported timer durations.")
    return settings


def settings_from_data(data: dict) -> AppSettings:
    if not isinstance(data, dict):
        raise ValueError("Invalid preferences.")
    known = asdict(AppSettings())
    return validate_settings(AppSettings(**{k: data.get(k, v) for k, v in known.items()}))
