"""Local application preferences, saved automatically on each change."""
import flet as ft
import theme
from state import StateContext
from settings import THEMES, PERIODS, FOCUS_MINUTES, SHORT_MINUTES, LONG_MINUTES
from components.screen import Screen
from components.states import LoadingState, ErrorState
from components.feedback import use_feedback
from i18n import use_translation, LANGUAGES


@ft.component
def SettingsSection(title: str, controls: list):
    t = use_translation()
    return ft.Container(padding=theme.Space.XL, bgcolor=ft.Colors.SURFACE,
        border=ft.Border.all(theme.BORDER_WIDTH, ft.Colors.OUTLINE_VARIANT),
        border_radius=theme.Radius.S,
        content=ft.Column(tight=True, spacing=theme.Space.L,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                ft.Text(t(title), theme_style=theme.Text.TITLE, color=ft.Colors.ON_SURFACE),
                *controls,
            ]))


@ft.component
def SettingChoice(field: str, label: str, value, choices: dict, save, busy: bool):
    t = use_translation()

    async def select(e):
        selected = e.control.value
        await save(field, int(selected) if isinstance(value, int) else selected)

    return ft.Row(controls=[ft.Dropdown(key=f"setting-{field}", label=t(label),
        value=str(value), expand=True, disabled=busy,
        options=[ft.DropdownOption(key=str(k), text=t(v)) for k, v in choices.items()],
        on_select=select)])


@ft.component
def AboutContent():
    t = use_translation()
    repository = "https://github.com/yashenkoxciv/dayboard"
    links = [
        ("Project on GitHub", repository),
        ("Documentation", f"{repository}/blob/HEAD/README.md"),
        ("Demo walkthrough", f"{repository}/blob/HEAD/docs/DEMO_WORKSPACE.md"),
        ("Agent integrations", f"{repository}/blob/HEAD/docs/AGENT_INTEGRATION.md"),
    ]
    return ft.Column(tight=True, spacing=theme.Space.L,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
            ft.Text("Dayboard", theme_style=theme.Text.HEADLINE, color=ft.Colors.ON_SURFACE),
            ft.Text(t("A desktop-first personal task manager built with Python and Flet."),
                color=ft.Colors.ON_SURFACE),
            ft.Text(t("Plan Yesterday, Today, and Tomorrow with optional goals, checklists, completed-work summaries, and a Pomodoro timer."),
                color=ft.Colors.ON_SURFACE_VARIANT),
            ft.Text(t("Your workspace stays on this device. No account or cloud sync is required; JSON backups let you transfer it."),
                color=ft.Colors.ON_SURFACE_VARIANT),
            ft.Text(t("Created by {author}", author="yashenkoxciv"),
                theme_style=theme.Text.LABEL, color=ft.Colors.ON_SURFACE_VARIANT),
            *[ft.OutlinedButton(content=t(label), url=url, tooltip=url)
              for label, url in links],
        ])


@ft.component
def SettingsScreen():
    t = use_translation()
    run_action, _ = use_feedback()
    state = ft.use_context(StateContext)
    busy, set_busy = ft.use_state(False)
    saved, set_saved = ft.use_state("")
    settings = state.settings

    async def save(field, value):
        if busy:
            return
        set_busy(True)
        set_saved("")
        ok, _ = await run_action(state.update_settings(**{field: value}),
                                 "Couldn't save this setting. Your previous setting is unchanged.")
        if ok:
            set_saved("Settings saved on this device.")
        set_busy(False)

    async def toggle_completed(e):
        await save("show_completed_today", e.control.value)

    if state.settings_status == "loading":
        body = LoadingState("Loading settings…")
    elif state.settings_status == "error":
        body = ErrorState("Couldn't load application settings. Your tasks are unaffected.", state.load_preferences)
    else:
        body = ft.Container(expand=True, max_width=theme.FORM_WIDTH,
            content=ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=theme.Space.XL,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                    ft.Text(t("Application settings"), theme_style=theme.Text.HEADLINE),
                    ft.Text(t("Changes save automatically on this device."), color=ft.Colors.ON_SURFACE_VARIANT),
                    SettingsSection("Language", [
                        SettingChoice("language", "Interface language", settings.language, LANGUAGES, save, busy),
                        ft.Text(t("Your task titles, notes, and tags are not translated."),
                            theme_style=theme.Text.LABEL, color=ft.Colors.ON_SURFACE_VARIANT),
                    ]),
                    SettingsSection("Appearance", [
                        SettingChoice("theme_mode", "Theme", settings.theme_mode, THEMES, save, busy),
                    ]),
                    SettingsSection("Task board", [
                        SettingChoice("default_period", "Default day for new tasks", settings.default_period,
                                      PERIODS, save, busy),
                        ft.Switch(label=t("Show completed tasks on Today"), value=settings.show_completed_today,
                                  key="setting-show_completed_today", disabled=busy, on_change=toggle_completed),
                        ft.Text(t("Hiding completed tasks does not delete them. Yesterday and Archive are unchanged."),
                                theme_style=theme.Text.LABEL, color=ft.Colors.ON_SURFACE_VARIANT),
                    ]),
                    SettingsSection("Pomodoro", [
                        SettingChoice("focus_minutes", "Focus duration", settings.focus_minutes,
                                      {n: t("{minutes} minutes", minutes=n) for n in FOCUS_MINUTES}, save, busy),
                        SettingChoice("short_break_minutes", "Short break", settings.short_break_minutes,
                                      {n: t("{minutes} minutes", minutes=n) for n in SHORT_MINUTES}, save, busy),
                        SettingChoice("long_break_minutes", "Long break", settings.long_break_minutes,
                                      {n: t("{minutes} minutes", minutes=n) for n in LONG_MINUTES}, save, busy),
                        ft.Text(t("A long break follows every four focus sessions. Running or paused sessions keep their current duration until Reset or the next session."),
                                theme_style=theme.Text.LABEL, color=ft.Colors.ON_SURFACE_VARIANT),
                    ]),
                    SettingsSection("About", [AboutContent()]),
                    ft.Text(t("Saving…" if busy else saved), key="settings-result", color=ft.Colors.PRIMARY),
                    ft.Text(t("Task backups are managed in Backup. These device preferences are not included in task backups."),
                            theme_style=theme.Text.LABEL, color=ft.Colors.ON_SURFACE_VARIANT),
                ]))
    return Screen("Settings", body, tab="/settings")
