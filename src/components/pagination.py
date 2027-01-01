"""Bound control construction even when a workspace contains years of records."""
import flet as ft
import theme
from i18n import use_translation

PAGE_SIZE = 50


def use_pagination(items, reset_key, page_size=PAGE_SIZE):
    selection, set_selection = ft.use_state((reset_key, 0))
    requested = selection[1] if selection[0] == reset_key else 0
    page = min(requested, max(0, (len(items) - 1) // page_size))
    start = page * page_size
    return items[start:start + page_size], Pagination(len(items), page, page_size,
        lambda value: set_selection((reset_key, value)))


@ft.component
def Pagination(total, page, page_size, on_page):
    t = use_translation()
    if total <= page_size:
        return ft.Container()
    pages = (total + page_size - 1) // page_size
    return ft.Row(wrap=True, spacing=theme.Space.M, run_spacing=theme.Space.S, controls=[
        ft.OutlinedButton(t("Previous"), disabled=page == 0, on_click=lambda: on_page(page - 1)),
        ft.Text(t("Page {page} of {pages} · {count} records", page=page + 1, pages=pages, count=total),
            theme_style=theme.Text.LABEL),
        ft.OutlinedButton(t("Next"), disabled=page + 1 >= pages, on_click=lambda: on_page(page + 1)),
    ])
