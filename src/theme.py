"""Dayboard design tokens."""
import flet as ft

SEED = "#7660A5"


class Space:
    XS = 4
    S = 8
    M = 12
    L = 16
    XL = 24
    XXL = 32


class Radius:
    S = 8
    M = 12
    L = 16


class Text:
    DISPLAY = ft.TextThemeStyle.DISPLAY_SMALL
    HEADLINE = ft.TextThemeStyle.HEADLINE_MEDIUM
    TITLE = ft.TextThemeStyle.TITLE_MEDIUM
    BODY = ft.TextThemeStyle.BODY_MEDIUM
    LABEL = ft.TextThemeStyle.LABEL_MEDIUM


MAX_CONTENT_WIDTH = 1440
FORM_WIDTH = 760
COMPACT_BREAKPOINT = 900
ICON_SIZE = 20
TAG_WIDTH = 160
BORDER_WIDTH = 1
EMPTY_PADDING = 32
NOTES_LINES = 7
DESCRIPTION_LINES = 3
TIMER_WIDTH = 400
TIMER_DIGITS = 56


def build_theme() -> ft.Theme:
    return ft.Theme(color_scheme_seed=SEED)


def build_dark_theme() -> ft.Theme:
    return ft.Theme(color_scheme_seed=SEED)
