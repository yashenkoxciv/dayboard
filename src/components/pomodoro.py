"""A small always-available Pomodoro launcher and its focus controls."""
import flet as ft
import theme
from timer_state import TimerContext, LABELS, format_remaining


@ft.component
def PomodoroLauncher():
    timer = ft.use_context(TimerContext)
    label = format_remaining(timer.remaining)
    if not timer.running and timer.remaining == timer.total:
        label = "Pomodoro"
    if timer.notice:
        label = "Focus ready" if timer.mode == "focus" else "Break ready"
    return ft.TextButton(label, key="pomodoro-open", icon=ft.Icons.TIMER,
                         tooltip=f"{LABELS[timer.mode]} · {format_remaining(timer.remaining)} · Open Pomodoro timer",
                         on_click=timer.open)


@ft.component
def PomodoroMode(mode: str, timer):
    def select():
        timer.select_mode(mode)

    selected = timer.mode == mode
    button = ft.FilledButton if selected else ft.OutlinedButton
    return button(LABELS[mode], key=f"pomodoro-mode-{mode}",
                  on_click=select, disabled=timer.running)


@ft.component
def PomodoroPanel():
    timer = ft.use_context(TimerContext)
    progress = 1 - timer.remaining / timer.total
    paused = not timer.running and timer.remaining != timer.total
    return ft.Container(width=theme.TIMER_WIDTH,
        content=ft.Column(tight=True, spacing=theme.Space.XL,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                ft.Row(wrap=True, spacing=theme.Space.S, run_spacing=theme.Space.S,
                       controls=[PomodoroMode(mode, timer, key=mode) for mode in timer.durations]),
                ft.Container(padding=theme.Space.XL, bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
                    border_radius=theme.Radius.L,
                    border=ft.Border.all(theme.BORDER_WIDTH, ft.Colors.OUTLINE_VARIANT),
                    content=ft.Column(tight=True,
                        spacing=theme.Space.M, horizontal_alignment=ft.CrossAxisAlignment.CENTER, controls=[
                            ft.Text(LABELS[timer.mode].upper(), theme_style=theme.Text.LABEL,
                                    color=ft.Colors.ON_SURFACE_VARIANT),
                            ft.Text(format_remaining(timer.remaining), key="pomodoro-time",
                                    size=theme.TIMER_DIGITS, weight=ft.FontWeight.W_600,
                                    color=ft.Colors.ON_SURFACE),
                            ft.Text("In progress" if timer.running else "Paused" if paused else "Ready when you are",
                                    key="pomodoro-status", color=ft.Colors.ON_SURFACE_VARIANT),
                            ft.ProgressBar(value=progress, border_radius=theme.Radius.S),
                        ])),
                ft.Row(wrap=True, alignment=ft.MainAxisAlignment.CENTER, controls=[
                    ft.FilledButton("Pause" if timer.running else "Resume" if paused else "Start",
                                    key="pomodoro-toggle", on_click=timer.pause if timer.running else timer.start),
                    ft.OutlinedButton("Reset", key="pomodoro-reset", on_click=timer.reset),
                ]),
                *([ft.Text(timer.notice, key="pomodoro-notice", color=ft.Colors.PRIMARY,
                           text_align=ft.TextAlign.CENTER)] if timer.notice else []),
                ft.Text(f"{timer.completed} focus session{'s' if timer.completed != 1 else ''} completed this run",
                        key="pomodoro-completed", text_align=ft.TextAlign.CENTER,
                        color=ft.Colors.ON_SURFACE_VARIANT),
                ft.Text(f"{timer.durations['focus'] // 60} min focus · "
                        f"{timer.durations['short'] // 60} min break · "
                        f"{timer.durations['long'] // 60} min after every 4 focus sessions. "
                        "The next session waits for Start. Close this panel to keep working; "
                        "the timer continues while the app is open. Timers reset when the app restarts.",
                        theme_style=theme.Text.LABEL, color=ft.Colors.ON_SURFACE_VARIANT),
            ]))
