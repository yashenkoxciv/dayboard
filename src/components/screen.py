"""Shared screen shell with compact desktop toolbar and status chrome."""
from collections.abc import Callable
from dataclasses import dataclass
import flet as ft
import theme
from i18n import use_translation
from components.pomodoro import PomodoroLauncher
from components.desktop_chrome import DesktopTabs, WorkspaceStatus

CompactContext = ft.create_context(True)


@dataclass(frozen=True)
class Tab:
    path: str
    label: str
    icon: ft.IconData
    selected_icon: ft.IconData


TABS = [
    Tab("/", "Tasks", ft.Icons.DASHBOARD, ft.Icons.DASHBOARD),
    Tab("/goals", "Goals", ft.Icons.FLAG, ft.Icons.FLAG),
    Tab("/archive", "Archive", ft.Icons.ARCHIVE, ft.Icons.ARCHIVE),
    Tab("/summary", "Summary", ft.Icons.INSIGHTS, ft.Icons.INSIGHTS),
    Tab("/backup", "Backup", ft.Icons.SAVE_AS, ft.Icons.SAVE_AS),
    Tab("/settings", "Settings", ft.Icons.SETTINGS, ft.Icons.SETTINGS),
]


@dataclass(frozen=True)
class PrimaryAction:
    label: str
    icon: ft.IconData
    on_click: Callable


@ft.component
def Screen(title: str, body: ft.Control, *, tab: str | None = None,
           actions: list[ft.Control] | None = None,
           primary: PrimaryAction | None = None, modal: bool = False):
    t = use_translation()
    compact = ft.use_context(CompactContext)
    page = ft.context.page
    view_path = ft.use_view_path()
    tab_index = next((i for i, t in enumerate(TABS) if t.path == tab), None)
    show_tabs = tab_index is not None and len(TABS) > 1

    def go_to_tab(e):
        page.navigate(TABS[e.control.selected_index].path)

    async def back_to_first_tab(e):
        await e.control.confirm_pop(False)
        page.navigate(TABS[0].path)

    workspace = ft.SafeArea(expand=True, content=ft.Container(
        expand=True, alignment=ft.Alignment.TOP_CENTER,
        padding=theme.Space.M,
        content=ft.Container(content=body, max_width=theme.MAX_CONTENT_WIDTH, expand=True),
    ))
    controls = []
    if show_tabs and not compact:
        controls.append(DesktopTabs(TABS, tab))
    controls.extend([workspace, WorkspaceStatus()])
    content = ft.Column(expand=True, spacing=0, controls=controls)
    bar_actions = [PomodoroLauncher(), *(actions or [])]
    if primary and not compact:
        bar_actions.append(ft.FilledButton(t(primary.label), icon=primary.icon, on_click=primary.on_click))
    bar_actions.append(ft.Container(width=theme.Space.M))
    return ft.View(
        route="/" if tab_index is not None else view_path,
        can_pop=not tab_index,
        on_confirm_pop=back_to_first_tab if tab_index else None,
        fullscreen_dialog=modal, padding=0, spacing=0,
        bgcolor=ft.Colors.SURFACE_CONTAINER,
        appbar=ft.AppBar(
            title=ft.Text(t(title), size=theme.FONT_BODY, weight=ft.FontWeight.W_600),
            toolbar_height=theme.TOOLBAR_HEIGHT,
            bgcolor=ft.Colors.SURFACE_CONTAINER, color=ft.Colors.ON_SURFACE,
            elevation=0, actions=bar_actions,
        ),
        navigation_bar=ft.NavigationBar(
            selected_index=tab_index,
            label_behavior=ft.NavigationBarLabelBehavior.ONLY_SHOW_SELECTED,
            destinations=[ft.NavigationBarDestination(icon=item.icon, selected_icon=item.selected_icon, label=t.tab_label(item.label), tooltip=t(item.label)) for item in TABS],
            on_change=go_to_tab,
        ) if show_tabs and compact else None,
        floating_action_button=ft.FloatingActionButton(
            icon=primary.icon, tooltip=t(primary.label), on_click=primary.on_click,
        ) if primary and compact else None,
        controls=[content],
    )
