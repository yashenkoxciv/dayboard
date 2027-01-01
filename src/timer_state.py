"""Session-only Pomodoro state, independent of task storage and navigation."""
import asyncio
import math
import logging
import time
import flet as ft

DURATIONS = {"focus": 25 * 60, "short": 5 * 60, "long": 15 * 60}
LABELS = {"focus": "Focus", "short": "Short break", "long": "Long break"}
log = logging.getLogger(f"app.{__name__}")
TimerContext = ft.create_context(None)


def format_remaining(seconds: int) -> str:
    minutes, seconds = divmod(max(0, seconds), 60)
    return f"{minutes:02d}:{seconds:02d}"


@ft.observable
class PomodoroState:
    def __init__(self):
        self.mode = "focus"
        self.durations = dict(DURATIONS)
        self.total = self.durations["focus"]
        self.remaining = self.total
        self.running = False
        self.completed = 0
        self.is_open = False
        self.notice = ""
        self._deadline = None
        self._seconds_left = float(self.remaining)

    def configure(self, settings):
        idle = not self.running and self.remaining == self.total
        self.durations = {"focus": settings.focus_minutes * 60,
                          "short": settings.short_break_minutes * 60,
                          "long": settings.long_break_minutes * 60}
        # Don't interrupt running or paused sessions; apply on reset or next session.
        if idle:
            self.total = self.durations[self.mode]
            self.remaining = self.total
            self._seconds_left = float(self.remaining)

    def open(self):
        self.is_open = True
        log.debug("Pomodoro opened: is_open=%s", self.is_open)

    def close(self):
        self.is_open = False

    def select_mode(self, mode: str):
        if self.running or mode not in DURATIONS:
            return
        self.mode = mode
        self.total = self.durations[mode]
        self.remaining = self.total
        self._seconds_left = float(self.remaining)
        self._deadline = None
        self.notice = ""

    def start(self):
        if self.running:
            return
        self._deadline = time.monotonic() + self._seconds_left
        self.notice = ""
        self.running = True

    def pause(self):
        if not self.running:
            return
        self.tick()
        if self.running:
            self.running = False
            self._deadline = None

    def reset(self):
        self.running = False
        self._deadline = None
        self.total = self.durations[self.mode]
        self.remaining = self.total
        self._seconds_left = float(self.remaining)
        self.notice = ""

    def tick(self):
        if not self.running or self._deadline is None:
            return
        self._seconds_left = max(0.0, self._deadline - time.monotonic())
        remaining = math.ceil(self._seconds_left)
        if remaining != self.remaining:
            self.remaining = remaining
        if remaining == 0:
            self._finish()

    def _finish(self):
        previous = self.mode
        self.running = False
        self._deadline = None
        if previous == "focus":
            self.completed += 1
            self.mode = "long" if self.completed % 4 == 0 else "short"
            self.notice = f"Focus complete! Time for a {LABELS[self.mode].lower()}."
        else:
            self.mode = "focus"
            self.notice = "Break complete! Ready for your next focus session?"
        self.total = self.durations[self.mode]
        self.remaining = self.total
        self._seconds_left = float(self.remaining)

    async def watch(self):
        # A deadline, not accumulated sleep intervals, avoids timer drift.
        # After a suspended window resumes, only the active session completes;
        # the next session waits for the user to press Start.
        while True:
            await asyncio.sleep(0.25)
            self.tick()
