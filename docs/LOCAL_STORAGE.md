# Local storage for long-lived workspaces

## One database, not one file per day

Dayboard uses the existing `database.local("dayboard")` database. Keep this database name and the existing document IDs when upgrading: changing either would create a different workspace. No migration or destructive rewrite is needed for this update.

Logical layout (not filesystem paths):

```text
dayboard
├── tasks/{database-generated-id}
│   └── title, description, notes, tags, scheduling, goal_id,
│       checklist, status history, history coverage, priority_order
├── goals/{database-generated-id}
│   └── title, description
└── agent_imports/{database-generated-id}
    └── import_id, source, payload fingerprint, goal/task key → ID maps

SharedPreferences
└── dayboard.preferences       # versioned settings; not task content
```

Each task and goal is an independent record. A normal task edit writes only that record, not a workspace-sized JSON file. Goal membership uses the stable `goal_id`, not a path or a copied goal title. Completion and reopening do not move records to another file or collection. The Archive is a view, not another copy of the data.

Descriptions, notes, checklists and status history stay with the task. This avoids joins and a large number of tiny files for the common task-detail view. Do not split the workspace by day: unfinished tasks roll forward, goals span months, and tasks can be reopened. Daily files would require cross-file rewrites and make links and historical reports harder to preserve.

The SDK owns physical database files, indexes, locking, and platform-specific locations. This application deliberately does not hard-code internal filenames, claim a particular native file format, or provide a writable database-file protocol. Do not modify the SDK's files or write task JSON into `src/`, the installation directory, or a synced copy of live database files. In the browser there is no ordinary app-data folder accessible to an external agent.

## How large collections are handled

- Startup reads records using **500-record cursor pages**, including every page. It does not silently stop at 100 or 1,000 tasks.
- Pages are decoded into the catalog without retaining another complete list of database snapshots. The event loop gets a chance to run between pages.
- Individual task edits update the in-memory catalog after persistence, without re-reading all historical tasks. Goal edits read back only newly created tasks.
- In-memory task-ID and goal-membership maps avoid repeated linear lookups and a full task scan for every goal card.
- The daily board scans a preselected set of unfinished/recently completed tasks rather than the entire completed archive. Rollover checks unfinished tasks only and writes changed records in bounded **200-record batches**. It is safe to retry after an interrupted rollover.
- Board day panes, Archive, Goals, linked-goal task lists, and detailed Summary results render **50 records per page**. Searches and Summary totals still use the whole matching catalog, not just the visible page.
- The goal-link selector shows up to 50 matching unassigned tasks; search to narrow it down. A goal can have more than 50 tasks, and its progress includes them all.
- Creating a goal with initial task titles is limited to 200 new tasks in one save. Additional tasks can be created or linked afterward; this is not a limit on goal size.

### Saved board priority

Tasks have an integer `priority_order` with a default of `0`, so older records and backups load without migration. Board columns sort by this rank, then status/title and stable task ID. Dragging changes only rank fields; it never adds status-history events or changes scheduling.

Ranks leave gaps so most drops update just the moved task. The first middle drop among equal ranks, or an exhausted gap, reallocates spaced ranks within that board column. Those rank-only updates are committed in one atomic batch to prevent a partially applied order. State changes after the save succeeds; on failure the list returns to its saved order. Historical tasks outside the column are not rewritten. Full database backups include ranks automatically.

Filtering and 50-record pagination limit which tasks can be dragged, not the saved ordering catalog: a drop resolves stable task IDs in the whole column and preserves the relative order of all other tasks.

### Boundaries, not a claim of unlimited scale

This design targets personal workspaces containing **thousands of ordinary text tasks**. The complete task/goal catalog, including notes and histories, is still loaded into memory so cross-task search, goal progress and all-time reports remain exact. Startup cost grows with stored content. The 50-record view pagination bounds control construction; it is not server-side/database pagination of the catalog.

Thousands of unusually large notes or very long status histories may still require a future metadata/detail split and query-backed report pages. No synthetic multi-thousand-record performance benchmark is claimed. The browser SDK also has a 200 MB combined records/files storage limit, and browser eviction rules apply. Installed desktop builds are preferable for a primary long-term workspace; they still need backups.

## Everyday operation and safety

1. Keep one desktop app window open for a workspace. Another process must not open the database to write while Dayboard holds it.
2. Export a full backup regularly and before a major import or upgrade. Awaited database writes are persistence, not an off-device backup.
3. Copy **exported backups**, not live database internals, to another disk or backup service.
4. Keep agent-import receipts: their persisted counterparts provide replay protection, and they travel in full workspace backups.
5. Do not prune status history or receipts automatically. This update introduces no automatic deletion, retention deadline, or archive cutoff.

A useful *user-managed* exchange/backup folder arrangement is:

```text
Dayboard-files/
├── backups/
│   └── 2027/01/dayboard-2027-01-01.json
├── agent-inbox/
│   └── planning-session-001.json
└── agent-receipts/
    └── planning-session-001.receipt.json
```

These folders are suggestions for files you or your agent save. Dayboard does **not** create/watch them, auto-import files, or write daily snapshots in the background. Choose folders and filenames in the save/open dialogs; use distinct names when keeping several backups from one day. The live database remains SDK-managed, outside this exchange structure.

## Backups, compatibility and privacy

The existing versioned Dayboard backup format is unchanged. A full export includes tasks, goals, original database metadata, and the new agent-import receipt collection. Old backups without receipts remain valid. Import uses non-overwriting ID merge; it is not synchronization. The imported-record count includes receipt records as well as tasks and goals.

A checked-in [demo backup](examples/dayboard-demo.json) and [guided walkthrough](DEMO_WORKSPACE.md) demonstrate a full export containing 9 task records and 3 goal records. Its archived tasks remain in the same task collection, its goal links survive import, and its status histories drive the documented report totals. It contains no agent-import receipts; those are added only when an agent bundle is confirmed. The fixed sample is a functional tour, not a storage-scale benchmark. Use a separate browser profile or fresh installation to explore without mixing demo records into everyday work.

Preferences remain device-local and are not included in workspace backups. Preview, published web, and installed apps each have separate storage. Browser storage can be cleared or evicted; preview data is not a substitute for an installed workspace and off-device backup.

Backups and agent files are not encrypted. Receipt files contain identifiers; agent bundles can contain private task text. Keep them out of public repositories unless intentionally sharing them.
