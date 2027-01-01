"""Traditional desktop navigation strip and workspace status bar."""
import flet as ft
import theme
from state import StateContext


@ft.component
def DesktopTab(tab, selected: bool):
    page = ft.context.page

    def navigate():
        page.navigate(tab.path)

    return ft.TextButton(tab.label, icon=tab.icon, on_click=navigate,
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
        content=ft.Row(spacing=theme.Space.S,
                       controls=[DesktopTab(tab, tab.path == active, key=tab.path) for tab in tabs]))


@ft.component
def WorkspaceStatus():
    state = ft.use_context(StateContext)
    status = {"loading": "Loading…", "error": "Storage unavailable", "ready": "Ready"}[state.status]
    return ft.Container(height=theme.STATUS_HEIGHT,
        bgcolor=ft.Colors.SURFACE_CONTAINER,
        border=ft.Border.only(top=ft.BorderSide(theme.BORDER_WIDTH, ft.Colors.OUTLINE_VARIANT)),
        padding=ft.Padding.symmetric(horizontal=theme.Space.L),
        content=ft.Row(spacing=theme.Space.L, controls=[
            ft.Text(status, theme_style=theme.Text.LABEL, color=ft.Colors.ON_SURFACE_VARIANT),
            ft.VerticalDivider(thickness=theme.BORDER_WIDTH),
            ft.Text(f"{len(state.tasks)} tasks", theme_style=theme.Text.LABEL,
                    color=ft.Colors.ON_SURFACE_VARIANT),
            ft.Container(expand=True),
            ft.Text("Local workspace", theme_style=theme.Text.LABEL, color=ft.Colors.ON_SURFACE_VARIANT),
        ]))
