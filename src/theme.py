"""Compact desktop styling and shared design tokens."""
import flet as ft

SEED = "#42658A"
FONT = "Segoe UI"


class Space:
    XS = 2
    S = 4
    M = 8
    L = 12
    XL = 16
    XXL = 24


class Radius:
    S = 2
    M = 2
    L = 3


class Text:
    DISPLAY = ft.TextThemeStyle.DISPLAY_SMALL
    HEADLINE = ft.TextThemeStyle.HEADLINE_MEDIUM
    TITLE = ft.TextThemeStyle.TITLE_MEDIUM
    BODY = ft.TextThemeStyle.BODY_MEDIUM
    LABEL = ft.TextThemeStyle.LABEL_MEDIUM


MAX_CONTENT_WIDTH = 1800
FORM_WIDTH = 760
COMPACT_BREAKPOINT = 900
ICON_SIZE = 16
TAG_WIDTH = 160
BORDER_WIDTH = 1
EMPTY_PADDING = 24
NOTES_LINES = 7
DESCRIPTION_LINES = 3
TIMER_WIDTH = 400
TIMER_DIGITS = 48
TOOLBAR_HEIGHT = 40
TAB_HEIGHT = 36
STATUS_HEIGHT = 26
ACTION_SIZE = 28
SEARCH_WIDTH = 320
FONT_SMALL = 11
FONT_BODY = 13
FONT_TITLE = 14
FONT_HEADING = 18


def build_theme() -> ft.Theme:
    return _build(False)


def build_dark_theme() -> ft.Theme:
    return _build(True)


def _build(dark: bool) -> ft.Theme:
    button = ft.ButtonStyle(
        shape=ft.RoundedRectangleBorder(radius=Radius.S),
        padding=ft.Padding.symmetric(horizontal=Space.L, vertical=Space.S),
        text_style=ft.TextStyle(size=FONT_BODY),
        visual_density=ft.VisualDensity.COMPACT,
        elevation=0,
    )
    text = ft.TextTheme(
        body_medium=ft.TextStyle(size=FONT_BODY, color=ft.Colors.ON_SURFACE),
        body_large=ft.TextStyle(size=FONT_BODY, color=ft.Colors.ON_SURFACE),
        title_medium=ft.TextStyle(size=FONT_TITLE, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE),
        headline_medium=ft.TextStyle(size=FONT_HEADING, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE),
        label_medium=ft.TextStyle(size=FONT_SMALL, color=ft.Colors.ON_SURFACE),
        label_large=ft.TextStyle(size=FONT_BODY, color=ft.Colors.ON_SURFACE),
    )
    palette = ft.ColorScheme(
        primary="#90B5DB" if dark else "#365F85",
        on_primary="#122738" if dark else "#FFFFFF",
        primary_container="#263E55" if dark else "#DFEAF5",
        on_primary_container="#E2EDF8" if dark else "#203E5A",
        surface="#202124" if dark else "#FFFFFF",
        on_surface="#E4E4E4" if dark else "#202020",
        on_surface_variant="#B3B5B8" if dark else "#5B6065",
        surface_container_low="#252629" if dark else "#F5F5F5",
        surface_container="#2A2B2E" if dark else "#EEEEEE",
        surface_container_high="#323437" if dark else "#E8E8E8",
        outline="#74777D" if dark else "#989DA3",
        outline_variant="#45484D" if dark else "#D0D3D6",
    )
    return ft.Theme(
        color_scheme_seed=SEED, color_scheme=palette, font_family=FONT,
        scaffold_bgcolor=ft.Colors.SURFACE_CONTAINER,
        navigation_bar_theme=ft.NavigationBarTheme(label_text_style=ft.TextStyle(size=FONT_SMALL)),
        text_theme=text,
        button_theme=ft.ButtonTheme(style=button),
        filled_button_theme=ft.FilledButtonTheme(style=button),
        outlined_button_theme=ft.OutlinedButtonTheme(style=button),
        text_button_theme=ft.TextButtonTheme(style=button),
        icon_button_theme=ft.IconButtonTheme(style=button),
        input_decoration_theme=ft.InputDecorationTheme(
            dense=True, filled=True, fill_color=ft.Colors.SURFACE,
            border=ft.OutlineInputBorder(border_radius=Radius.S),
            content_padding=ft.Padding.symmetric(horizontal=Space.M, vertical=Space.M),
        ),
    )
