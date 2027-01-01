# Dayboard

Dayboard is a desktop-first personal task manager built with Python and [Flet](https://flet.dev/). It combines a lightweight task workflow with space for descriptions, notes, and tags, organized around three days: **Yesterday**, **Today**, and **Tomorrow**.

The goal is to keep daily planning focused without losing unfinished work or the context behind a task. Tasks are saved locally; no account or cloud service is required.

## Screenshot

![Dayboard desktop task manager with Yesterday, Today, and Tomorrow panels](docs/dayboard.png)

*Current Windows 11 desktop UI populated from the downloadable demo backup, captured January 2, 2027 at 1280 × 720. Includes drag handles and refreshed status/action icons; unfinished demo work has rolled into Today.*

[Goals screenshot](docs/dayboard-goals.png) · [Summary screenshot](docs/dayboard-summary.png)

## Try the demo workspace

Download [dayboard-demo.json](docs/examples/dayboard-demo.json), then open **Backup → Import JSON backup**. It is a complete, importable workspace containing **3 goals and 9 tasks**: an achieved goal, a partially completed goal, an empty goal, independent tasks, checklists, notes, archived work, and a task that was reopened and completed again.

Use a fresh installation or separate browser profile for a clean demo. Importing into an existing workspace adds the demo records alongside your own; export your personal backup first. Reimporting does not overwrite or reset existing records. This file is a full backup, **not** an agent proposal.

Follow the [demo walkthrough](docs/DEMO_WORKSPACE.md) for the complete task list, checklist/goal exercises, language and timer tour, and expected report totals. Before editing the tasks, **Summary → All time** shows **5 completed tasks**, **1 reopening**, and **5 h New / 7 h Ongoing / 30 m Done**. The snapshot uses fixed January 2027 dates: on later imports, unfinished work rolls forward and older completions appear in Archive. Device preferences and Pomodoro sessions are not included.

## Features

- **Three-day board:** side-by-side day panels on wide windows and period tabs on narrow windows.
- **Task workflow:** New → Ongoing → Done, with the option to reopen completed tasks.
- **Drag-to-prioritize:** drag the dotted handle beside a task title up or down within its day column. Higher tasks have higher priority; the order saves locally and travels in backups.
- **Optional goals:** lightweight epics with a title, optional description, linked tasks, and live progress. Create a goal with new tasks, link existing tasks, or keep using tasks without goals.
- **Optional checklists:** add, edit, remove, and check off task items. Completing every item automatically completes the task; unchecking an item reopens it.
- **Task details:** title, description, notes, one or more tags, creation date, last status-change date, planned date, and completion date when applicable.
- **Quick actions:** start a task, mark it done, defer it to tomorrow, or bring it back to today.
- **Automatic daily rollover:** unfinished work moves forward instead of being left behind.
- **Search:** find tasks by title, description, notes, or tags on the board and in the archive.
- **Archive:** retain older completed tasks together with their notes and dates.
- **Summary:** review completed work by Today, Last 7 days, Last 30 days, or All time; filter by goal and tag; see completion counts, elapsed status-time distribution, average creation-to-completion time, reopenings, and task context.
- **Three interface languages:** English, Russian, and Kazakh, selected in Settings and saved on this device. Task titles, descriptions, notes, and tags remain exactly as entered.
- **Local persistence:** record-based local storage, paged reads, targeted saves, and bounded list rendering for a growing task history. Tasks survive app restarts on the same device and workspace.
- **Agent integrations:** review and import plain JSON proposals that create goals and tasks together, with validation, stable IDs, and duplicate-retry protection. No network server or account required.
- **Portable backups:** export and import a versioned JSON backup.
- **Pomodoro timer:** an always-available focus tool with start, pause, resume, reset, and short/long breaks.
- **Classic desktop interface:** a compact toolbar and tabs, bordered day panes, dense task rows, and a local-workspace status bar. Narrow windows retain period tabs and bottom navigation.
- **Settings:** choose English, Russian, or Kazakh; choose Light, Dark, or Follow system; set the default day for new tasks; show or hide completed tasks on Today; customize focus and break durations. Preferences save automatically on this device and are separate from task backups.

## How the board works

| Period | Tasks shown |
| --- | --- |
| Yesterday | Only tasks completed yesterday. |
| Today | Tasks planned for today, unfinished tasks carried over from previous days, and tasks completed today. |
| Tomorrow | Unfinished tasks deferred or created for tomorrow. |
| Archive | Completed tasks older than yesterday. |

New tasks can be planned for Today or Tomorrow and begin with the **New** status, unless a nonempty checklist is already fully checked when saved. Each task requires a title and at least one tag; tags are entered as a comma-separated list.

Day boundaries follow the device's local calendar. The app checks for a new day while open and applies rollover when loading tasks. Moving an unfinished task to another day does not change its status-change timestamp. Completing a task records today's completion date. Reopening it returns it to Today with the Ongoing status.

Editing a completed task's ordinary details preserves its completion date and status. Checklist changes can complete or reopen it.

### Prioritizing tasks

Drag the dotted handle beside a task title to place it above or below another task in the same column. The top is the highest priority. This works in Yesterday, Today, and Tomorrow; dragging changes order only, not status, planned date, or status history. Use the existing day-move buttons to reschedule tasks.

The order is saved automatically and survives restarts and full-workspace backups. Tasks retain their priority rank when their status or day changes. Tasks without a custom rank use the original Ongoing → New → Done, then title ordering. Older records and backups need no migration.

When searching, you can reorder the matching tasks; other tasks keep their relative order. Lists still show 50 tasks per page, and dragging is within the current page. Clear the search to see the full column order.

## Typical workflow

1. Select **New task** and enter a title, tags, and any useful context.
2. Choose Today or Tomorrow and save the task.
3. Open a task card to read its details or edit its description and notes.
4. Start the task to move it from New to Ongoing.
5. Mark it Done when finished, or use **Move to tomorrow** when today is full.
6. Browse the Archive to revisit older completed work.

## Goals and checklists

**Goals** are optional, lightweight epics. Open **Goals → New goal**, enter a title and optional description, and optionally enter initial task titles, one per line. These tasks are created in Today with the personal tag in the same save as the goal.

- Open a goal to see its linked tasks and progress, edit its details, or create another task directly in that goal.
- On the task board, each goal appears on its own flag-marked line, separate from status, checklist progress, and tags.
- Use **Link an existing task** on the goal, or the optional **Goal** selector in **Edit task**. Each task belongs to at most one goal. Selecting another goal moves the link; **No goal** removes it.
- **Unlink** keeps the task and its checklist; it only removes the goal association.
- A goal is **Achieved** when it has at least one linked task and all its tasks are Done. Goals without tasks stay Open. Reopening, adding, moving, or unlinking tasks recalculates progress immediately.
- Tasks need neither a goal nor a checklist. Existing tasks are unchanged.

**Checklists** can be created and edited in the task form. In task details, add items, remove items, or check them off; changes save automatically.

- Completing every item in a nonempty checklist marks the task Done and records today's completion date.
- Unchecking an item or adding an unfinished item to a completed task reopens it as Ongoing in Today.
- **Mark done** also checks every checklist item. **Reopen task** unchecks the first item so the task can remain open, while preserving the rest of its progress.
- Removing the final item leaves an ordinary task with its current status. An empty checklist never automatically completes a task.
- Goal links and checklist items are stored locally and included in workspace backups. Older tasks and older backups load with no goal and an empty checklist.

## Summary and status history

Open **Summary** to review tasks that are currently Done. Choose Today, Last 7 days, Last 30 days, or All time, then optionally narrow the results to a goal (or No goal) and a tag. The rolling ranges include today and use the device's local calendar. Filters use each task's most recent completion date and its current goal and tags.

The panel shows:

- Completed-task count and average time from creation to the most recent completion.
- Recorded reopenings, tasks with checklists, and manual versus checklist completion counts.
- Recorded time and percentage distribution across New, Ongoing, and Done.
- Individual completed tasks with their goal, completion timestamp, status durations, checklist results, description, and notes. Select a task to open its details.

Task details also include a **Status timing** panel and a chronological status history with the reason for each transition. Open tasks refresh their displayed elapsed time periodically.

### What the timings mean

These are **elapsed calendar durations, not active working time, effort estimates, or Pomodoro totals**. They include time while Dayboard is closed. The latest transition into Done stops a completed task's clock. Time in Done only includes earlier completed intervals followed by a reopening. Reopened tasks leave the completed-work summary until they are completed again.

New tasks record their history from creation. Existing tasks and older backups may only contain the latest status-change timestamp: these are marked as having **partial history**. Dayboard does not invent earlier transitions or completion methods. Unknown durations appear as **—**, and aggregate timing totals include only recorded intervals. A creation-to-completion duration can still be available from the original timestamps even when the earlier status distribution is unknown.

Status history is saved locally with each task and included in backups. Interface language and other device preferences remain separate from task backups.

## Backups and transfer

Open **Backup** from the navigation to export or import a workspace.

### Export

**Export JSON backup** creates a `dayboard-YYYY-MM-DD.json` file containing a complete encoded database archive. It includes task and goal records, checklist items, goal links, status histories, IDs, notes, tags, and original database timestamps.

The JSON file is a backup container, not a plain task list intended for manual editing. Agent import receipts are included as workspace records too; the imported-record count is not just a task count.

### Import

**Import JSON backup** adds records that are missing from the current workspace. Existing records with the same ID are **kept unchanged**, even when the backup contains a newer version. Import is therefore a non-overwriting merge, not synchronization.

For an exact transfer to another device, import into a fresh workspace. After import, unfinished tasks from past days roll forward to Today.

The checked-in [demo workspace backup](docs/examples/dayboard-demo.json) uses this same full-backup format. See its [walkthrough and date behavior](docs/DEMO_WORKSPACE.md) before importing it.

### Storage and privacy

- Data stays in the local database; there is no account system or automatic cloud sync.
- The Studio preview, a published web app, and installed apps each have separate local storage.
- Browser storage can be cleared by the browser or the user. Keep regular backups of important work.
- Backup files are **not encrypted** and contain recoverable task content. Store them somewhere appropriate for the sensitivity of your notes.

## Long-term local storage

The database keeps separate task, goal, and agent-receipt records, rather than rewriting one large JSON file or moving tasks between daily folders. Normal edits save only changed records. Startup reads use 500-record cursor pages, rollover writes are chunked, and lists render at most 50 records per page while search, progress, and summary totals cover all matching records.

The app still holds the task catalog in memory after loading; this is not an unlimited-size database browser, and no multi-thousand-task performance benchmark is claimed. Prefer an installed app and regular backups for long-term use. See [local storage and file organization](docs/LOCAL_STORAGE.md) for limits, backup folder suggestions, and compatibility details.

## External agents

Open **Backup → Open agent integrations** to open or paste an agent's JSON proposal, validate it, review it, and explicitly create its goals and tasks. Existing records are never overwritten. A saved receipt maps proposal keys to real IDs; retrying the same import returns that receipt without duplicating work.

- [Integration protocol and agent instructions](docs/AGENT_INTEGRATION.md)
- [JSON Schema](docs/agent-bundle.schema.json)
- [Agent starter bundle](docs/examples/agent-bundle.json) — creates new work through agent review
- [Full demo workspace and walkthrough](docs/DEMO_WORKSPACE.md) — loads saved task states through backup import
- [Repository agent guide](AGENTS.md)

This is a local, user-approved import workflow, not an HTTP/MCP server, watched folder, or unattended database API.

## Pomodoro timer

Select **Pomodoro** in the header of any screen to open the timer without leaving your task or losing a form draft.

- **Focus:** 25 minutes.
- **Short break:** 5 minutes after a focus session.
- **Long break:** 15 minutes after every fourth completed focus session.
- Use **Start**, **Pause / Resume**, and **Reset** to control the current session.
- To switch modes manually, pause the timer first. Selecting a mode starts a fresh countdown for that mode.
- Close the timer panel to continue working. Its countdown stays visible in the header while you navigate between screens.
- At completion, a message appears in the timer panel and the header changes to **Break ready** or **Focus ready**. The next session waits for you to press Start; it does not begin automatically.

The timer uses a deadline rather than counting sleep intervals to avoid drift while running. If the app is suspended, it catches up when execution resumes. Timers and the completed-session count last only for the current app run: they reset when the app restarts and are not included in backups. There are no sounds, system notifications, or closed-app alarms.

## Technology and structure

The project uses **Python 3.12+**, **Flet**, and **fletbase-sdk** for its local database. Dependencies and app metadata are declared in `pyproject.toml`.

The interface uses declarative Flet components, hooks, shared observable state, and router-based navigation. Screens call application actions; persistence and file dialogs are kept outside the views.

```text
pyproject.toml             Project metadata and dependencies
src/
  main.py                 Application entry point, themes, and logging
  app.py                  Contexts, lifecycle, and routes
  theme.py                Shared design tokens
  models.py               Immutable task records and form drafts
  tasks.py                Scheduling and checklist rules, validation, and formatting
  goals.py                Goal validation and derived progress
  task_history.py         Status transitions and elapsed-time accounting
  i18n.py                 Translation context and locale-aware formatting
  translations/           English message keys with Russian and Kazakh catalogs
  state.py                Observable state and persistence actions
  timer_state.py          Session-only Pomodoro countdown and cycle logic
  storage.py              Typed local database access and chunked reads/writes
  agent_models.py         Agent proposal and receipt records
  agent_import.py         Pure validation for the versioned agent protocol
  agent_storage.py        Atomic create-only imports and replay protection
  backup.py               Versioned JSON backup encoding and validation
  services/backups.py     Save/open file dialogs
  components/             Screen shell, task cards, panels, and feedback
  views/                  Board, task and goal details/forms, archive, summary, backups, settings
  assets/icon.svg         Application icon
```

### Main routes

| Route | Screen |
| --- | --- |
| `/` | Three-day board |
| `/tasks/new` | Create task |
| `/tasks/:id` | Task details |
| `/tasks/:id/edit` | Edit task |
| `/goals` | Optional goals and progress |
| `/goals/new` | Create goal and optional initial tasks |
| `/goals/:goal_id` | Goal details and task linking |
| `/goals/:goal_id/edit` | Edit goal |
| `/goals/:goal_id/tasks/new` | Create task linked to goal |
| `/archive` | Older completed tasks |
| `/summary` | Completed-work summary and timing distribution |
| `/backup` | Backup and transfer |
| `/backup/agents` | Review agent proposals and save import receipts |
| `/settings` | Language, appearance, board, and timer preferences |

## Working in Flet Studio

Open the project and use **Run** to launch the preview. Project dependencies are installed from `pyproject.toml`. The primary layout is designed for desktop use, with adaptive layouts for narrower windows.

Use the preview to create and organize tasks, but export a backup before moving your workspace to an installed app or another device.
