"""Traditional desktop navigation strip and workspace status bar."""
import flet as ft
import theme
from i18n import use_translation
from state import StateContext


@ft.component
def DesktopTab(tab, selected: bool):
    t = use_translation()
    page = ft.context.page

    def navigate():
        page.navigate(tab.path)

    return ft.TextButton(t(tab.label), icon=tab.icon, on_click=navigate,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=theme.Radius.S),
            bgcolor=ft.Colors.SURFACE if selected else ft.Colors.TRANSPARENT,
            color=ft.Colors.PRIMARY if selected else ft.Colors.ON_SURFACE,
            side=ft.BorderSide(theme.BORDER_WIDTH, ft.Colors.OUTLINE_VARIANT)
                 if selected else ft.BorderSide(0, ft.Colors.TRANSPARENT),
        ))


@ft.component
def DesktopTabs(tabs, active: str):
    return ft.Container(height=theme.TAB_HEIGHT,
        padding=ft.Padding.symmetric(horizontal=theme.Space.M),
        bgcolor=ft.Colors.SURFACE_CONTAINER,
        border=ft.Border.only(bottom=ft.BorderSide(theme.BORDER_WIDTH, ft.Colors.OUTLINE_VARIANT)),
        content=ft.Row(spacing=theme.Space.S, scroll=ft.ScrollMode.AUTO,
                       controls=[DesktopTab(tab, tab.path == active, key=tab.path) for tab in tabs]))


@ft.component
def WorkspaceStatus():
    t = use_translation()
    state = ft.use_context(StateContext)
    status = {"loading": "Loading…", "error": "Storage unavailable", "ready": "Ready"}[state.status]
    return ft.Container(height=theme.STATUS_HEIGHT,
        bgcolor=ft.Colors.SURFACE_CONTAINER,
        border=ft.Border.only(top=ft.BorderSide(theme.BORDER_WIDTH, ft.Colors.OUTLINE_VARIANT)),
        padding=ft.Padding.symmetric(horizontal=theme.Space.L),
        content=ft.Row(spacing=theme.Space.L, controls=[
            ft.Text(t(status), theme_style=theme.Text.LABEL, color=ft.Colors.ON_SURFACE_VARIANT),
            ft.VerticalDivider(thickness=theme.BORDER_WIDTH),
            ft.Text(t("{count} tasks", count=len(state.tasks)), theme_style=theme.Text.LABEL,
                    color=ft.Colors.ON_SURFACE_VARIANT),
            ft.Container(expand=True),
            ft.Text(t("Local workspace"), theme_style=theme.Text.LABEL, color=ft.Colors.ON_SURFACE_VARIANT),
        ]))
