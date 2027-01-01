# Explore Dayboard with the demo workspace

[Download the full workspace backup](examples/dayboard-demo.json) · [Board](dayboard.png) · [Goals](dayboard-goals.png) · [Summary](dayboard-summary.png)

The backup contains **3 goals and 9 tasks** with descriptions, notes, tags, goal links, checklists, and complete status histories. It was exported through the same SDK archive and Dayboard JSON envelope used by **Export JSON backup**. It contains no personal workspace content or agent-import receipts.

## Load it safely

1. Download `docs/examples/dayboard-demo.json` as a file (use **Raw / Download** when browsing the repository). Do not save the repository's HTML page.
2. Prefer a fresh Dayboard installation or a separate browser profile for exploration. Dayboard has no built-in workspace switcher. If you use your everyday workspace, export your own backup first: the demo will be added alongside your tasks.
3. Open **Backup → Import JSON backup** and select the downloaded file. Do **not** use **Open agent integrations** for this file.
4. In a fresh workspace, the import creates **12 records: 9 tasks and 3 goals**. Check the board, Goals, Archive, and Summary.
5. For the screenshots' appearance, choose **Settings → English**, **Dark**, and show completed tasks on Today. Preferences are not part of the backup.

Import is a non-overwriting merge. Importing this file again does not duplicate its records and does not reset records you have edited. To start the walkthrough over exactly, use another fresh workspace; never clear your everyday workspace just to reset a demonstration.

### Dates and screenshots

This is a fixed snapshot anchored to **January 1, 2027**, with status timestamps carrying a **UTC+05:00** offset. The screenshots were refreshed on **January 2, 2027** using the current Windows 11 preview at **1280 × 720**, in English and Dark mode. They include drag-to-prioritize handles, the upper-right Tomorrow arrow, and distinct New / Ongoing / Done icons. Import does not rebase dates or rewrite history.

The refreshed board therefore shows **1 task Yesterday, 4 Today, and 0 Tomorrow**, with **4 older completions in Archive**. Goals still show 1 / 3, 2 / 2, and 0 / 0; the Summary screenshot uses **All time** and retains the original totals. The downloadable backup is unchanged.

On later dates, unfinished tasks planned in the past roll forward to Today, completed tasks move naturally into Archive, and Tomorrow can be empty. Choose **Summary → All time** to retain the report below regardless of today's date. Displayed timestamps use your device's time zone. The day-panel counts below describe the reference date, not a promise of identical panels forever.

## What is in the file?

### Goals

| Goal | Linked tasks done | What it demonstrates |
| --- | --- | --- |
| Publish the neighborhood field guide | 1 / 3 | A lightweight epic spanning completed, ongoing, and future work. |
| Set up a calm workspace | 2 / 2 | An automatically Achieved goal, including a task now in Archive. |
| Build a Kazakh reading habit | 0 / 0 | An optional goal created before its first task; it remains Open. |

![Three goals showing empty, achieved, and partially completed states](dayboard-goals.png)

### Tasks on the reference date

| Task | Location | Status | Goal / checklist |
| --- | --- | --- | --- |
| Outline the field guide | Yesterday | Done | Field guide; manual completion. |
| Clear the planning desk | Yesterday | Done | Calm workspace; checklist 2 / 2. |
| Draft the riverside chapter | Today | Ongoing | Field guide; checklist 1 / 3. |
| Send the reading list | Today | New | Independent task; no checklist. |
| Review the weekly plan | Today | Done | Independent; checklist 3 / 3; reopened once. |
| Publish the first edition | Tomorrow | New | Field guide; checklist 0 / 3. |
| Export and check a workspace backup | Tomorrow | New | Independent; checklist 0 / 2. |
| Arrange daily shortcuts | Archive | Done | Calm workspace; completed December 29. |
| Capture last week's lessons | Archive | Done | Independent; completed December 28. |

Totals: **5 Done, 1 Ongoing, 3 New**; **5 linked and 4 independent tasks**; **5 tasks with checklists**. The initial board shows 2 tasks Yesterday, 3 Today, and 2 Tomorrow; Archive holds the other 2.

![Three-day board populated from the downloadable backup](dayboard.png)

## Hands-on walkthrough

### 1. Read a task and complete a checklist

Open **Draft the riverside chapter**. Its goal is on a separate flag-marked line, apart from status and tags. Read the description and notes, then check **Check access details** and **Proofread the chapter**.

The last check automatically marks the task Done. The field-guide goal advances from 1 / 3 to 2 / 3. Uncheck an item to reopen the task as Ongoing; progress returns to 1 / 3. New transitions use the actual local time, so your subsequent report will differ from the original snapshot.

### 2. Achieve and reopen a goal

Open **Set up a calm workspace** in Goals. Both linked tasks are Done, so the goal is Achieved even though one task is in Archive. Open **Clear the planning desk** and uncheck a checklist item: the task reopens and the goal becomes Open. Recheck the item to achieve it again.

For the field-guide goal, finishing **Draft the riverside chapter** and **Publish the first edition** achieves the entire goal automatically. There is no separate manual achievement switch.

### 3. Try optional linking

Open **Build a Kazakh reading habit**. It has no tasks and is not achieved. Search for **Send the reading list** under **Link an existing task**, select it, and link it. The goal now has one unfinished task. **Unlink** removes only the association; the task remains available independently. You can also create a task directly from a goal or change its optional Goal field in Edit task.

### 4. Plan and find work

Use the board search for `writing` or `backup`. Start **Send the reading list**, move it to Tomorrow, then bring it back to Today. Scheduling changes do not themselves reset status timing. Open Archive to read the completed shortcuts and lessons tasks; search still includes their notes and tags.

### 5. Understand the report

Before editing any demo tasks, open **Summary**, choose **All time**, **All goals and unassigned**, and **All tags**. On the reference date, Last 7 days produces the same result.

| Metric | Original snapshot |
| --- | --- |
| Completed tasks | 5 |
| Average creation → completion | 2 h 30 m |
| Recorded reopenings | 1 |
| Completed tasks with checklists | 2 |
| Completion methods | 3 manual · 2 checklist · 0 unknown |
| New | 5 h · 40% |
| Ongoing | 7 h · 56% |
| Done before a reopening | 30 m · 4% |

These are curated elapsed-calendar histories demonstrating the report, not an effort benchmark or Pomodoro totals. All five completed tasks have full history. The average uses each task's first recorded creation event and final completion; database insertion metadata records when the fixture was assembled.

**Review the weekly plan** contains the sequence New → Ongoing → Done → Ongoing → Done. Its first Done interval contributes 30 minutes; its final Done interval stops the clock. Open its details to inspect the timeline. Filter the summary to the field-guide goal or the `planning` tag, then clear the filters to restore the totals.

![Completed-work metrics and recorded status-time distribution](dayboard-summary.png)

### 6. Explore settings and Pomodoro

Switch between English, Russian, and Kazakh in Settings. Interface labels change, but the authored task and goal text stays as entered. Try Light / Dark / Follow system, default task day, completed-task visibility, and focus/break durations.

Open Pomodoro from any screen, start a session, pause/resume, and reset. The timer is session-only: the backup does not contain running timers, focus sessions, preferences, or language settings.

### 7. Export your changes and try an agent proposal

Export another JSON backup after experimenting. Keep it under a different filename so the original demo remains available.

For agent creation, use the separate [agent starter bundle](examples/agent-bundle.json) in **Backup → Open agent integrations**, validate, review, and explicitly create its records. Save the receipt; retry the unchanged bundle to see replay protection. This adds records and changes workspace totals; the starter bundle is not already imported into this snapshot.

See the [agent protocol](AGENT_INTEGRATION.md) for the exact proposal format and [local storage guide](LOCAL_STORAGE.md) for long-term backup organization. The full workspace backup preserves existing state and history; the agent proposal creates new work only. They are intentionally different formats.

## Verification and privacy

The fixture was generated in a separate documentation database and its SDK archive was round-tripped into another isolated database. Verification checked 9 tasks, 3 goals, one recorded reopening, and completed-task status totals of 18,000 / 25,200 / 1,800 seconds. Screenshots were captured from that dataset, not from a personal workspace.

The file is deliberately shareable task content. Dayboard backups in general are not encrypted: inspect what you publish and keep personal backups private. This small walkthrough demonstrates functionality; it is not a thousands-of-tasks performance test.
