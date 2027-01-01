# External agent integration — Dayboard v1

Any agent capable of producing a UTF-8 JSON file can propose new Dayboard goals and tasks. No SDK, account, secret, Cloud service or particular AI tool is required.

**Supported transport:** explicit local file import or pasted JSON, approved in the application. **Not provided:** HTTP endpoints, MCP tools, a command-line database writer, a watched inbox, or unattended remote control. An external process cannot access the browser preview's private database. Never try to edit native database internals or encode a handcrafted Dayboard backup.

## Quick start

1. Give the agent this document, [the JSON Schema](agent-bundle.schema.json), and your planning request. Repository-level [AGENTS.md](../AGENTS.md) provides a short integration instruction.
2. Have it save an ordinary JSON bundle. A complete [starter bundle](examples/agent-bundle.json) is included. Change `import_id` for a genuinely new request.
3. In Dayboard, open **Backup → Open agent integrations**. Open the file, or paste its JSON and choose **Validate and review**.
4. Inspect the raw JSON, including descriptions, goal links and notes. The compact review lists at most 10 goal titles and 20 task titles; it is not a full diff.
5. Select **Create goals and tasks**. Merely opening, pasting or validating a file writes nothing.
6. Save the displayed **import receipt** and return it to the agent. It maps the agent's bundle-local keys to real Dayboard IDs. `created: false` means the same bundle was already committed; no duplicate records were added.

The entire set of goals, tasks and its replay-protection receipt is committed in one database batch. Existing user content is never updated or deleted by this protocol. The normal app workflow remains available without agents or goals.

## Two different sample files

- [Full demo workspace backup](examples/dayboard-demo.json): 3 goals and 9 tasks with saved statuses, checklists, and histories. Load it through **Backup → Import JSON backup**; explore it with the [demo walkthrough](DEMO_WORKSPACE.md). It is not an agent proposal and is rejected by agent validation.
- [Agent starter bundle](examples/agent-bundle.json): editable plain JSON proposing new goals and tasks. Load it through **Backup → Open agent integrations**. Tasks start New with unchecked items; it does not recreate the demo's completed work or status histories.

The demo's reading-list task illustrates goal-less work, its field-guide tasks illustrate goal grouping, and its empty reading-habit goal illustrates goal-only planning. Agents can propose those shapes, but must never fabricate completion histories. To extend a goal from the demo, copy its real ID from that goal's route after importing; do not assume IDs from titles or invent them. The starter bundle is a separate planning request, not a receipt already present in the demo backup.

## Request format

```json
{
  "format": "dayboard-agent",
  "version": 1,
  "import_id": "planner:2027-01-01:workspace-review-001",
  "source": "personal-planner",
  "goals": [
    {"key": "workspace", "title": "Organize the workspace", "description": "Keep everyday planning easy."}
  ],
  "tasks": [
    {
      "key": "review",
      "title": "Review the task backlog",
      "description": "Choose the next useful actions.",
      "notes": "Leave uncertain priorities for review.",
      "tags": ["planning"],
      "period": "today",
      "goal_key": "workspace",
      "checklist": ["Review open tasks", "Choose three next actions"]
    },
    {"key": "backup", "title": "Export a workspace backup", "period": "tomorrow"}
  ]
}
```

`goals` and `tasks` are optional arrays, but their combined size must be **1–200 records**. Goal-only and task-only bundles are valid. Goal-less tasks are first-class.

### Bundle fields

| Field | Required | Meaning |
|---|---|---|
| `format` | yes | Exactly `dayboard-agent`. |
| `version` | yes | Integer `1`, not a string or boolean. |
| `import_id` | yes | Stable, unique request identity within this workspace. Reuse it when retrying the same request. |
| `source` | no | Human-readable origin, 1–120 characters. Default `external-agent`. Advisory metadata, **not authentication**. |
| `goals` | no | New goal specifications. Defaults to `[]`. |
| `tasks` | no | New task specifications. Defaults to `[]`. |

`import_id` and all `key` values contain 1–160 ASCII letters/digits, `.`, `_`, `:`, `/`, `-`, beginning with a letter or digit. These are logical identifiers, never filesystem paths. Use a namespaced identity such as `planner:2027-01-01:request-001` to avoid collisions.

### Goal specification

| Field | Required | Meaning |
|---|---|---|
| `key` | yes | Unique among goals in this bundle. |
| `title` | yes | Nonblank text, at most 240 characters before trimming. |
| `description` | no | Text, at most 20,000 characters; default empty. |

Goals cannot be marked achieved by the agent. A goal is achieved when it has at least one linked task and all linked tasks are Done.

### Task specification

| Field | Required | Meaning |
|---|---|---|
| `key` | yes | Unique among tasks in this bundle. |
| `title` | yes | Nonblank text, at most 240 characters before trimming. |
| `description`, `notes` | no | Text, at most 20,000 characters each; default empty. |
| `tags` | no | Array of 1–20 nonblank strings, at most 80 characters each. Default `["personal"]`. |
| `period` | no | `today` (default) or `tomorrow`, relative to the device's local date **when creation is confirmed**. |
| `goal_key` | no | A goal's `key` from this same bundle. |
| `goal_id` | no | An existing Dayboard goal ID, obtained from an earlier receipt. |
| `checklist` | no | Up to 100 nonblank strings, at most 500 characters each. Default `[]`. |

Use at most one of `goal_key` and `goal_id` (null/omitted means no link). An unknown `goal_key` fails validation; a nonexistent `goal_id` rejects the import before any writes. Never guess goal IDs or put a goal's title in `goal_id`. To link to a goal originally made in the UI, its ID can be read from that goal's `/goals/{id}` route; it is not a disk path.

Tags are trimmed, a leading `#` is removed, and duplicates are removed in order. Empty normalized tags and commas inside a tag are rejected. Task/goal titles and checklist strings are trimmed; descriptions and notes are kept verbatim. User-facing text may be English, Russian, Kazakh or other Unicode text; UI language does not translate it.

Every imported task starts **New**, with unchecked checklist items and a real creation/status-history event at import time. Historical timestamps, completion flags, user task IDs, arbitrary scheduling dates, `status`, and `done` fields are intentionally not accepted. This prevents generated work from fabricating completed-work statistics. Complete and manage the tasks normally after import.

Unknown JSON fields, duplicate JSON properties, unsupported versions, invalid types, empty bundles and files larger than **1 MiB** are rejected. JSON comments, Markdown fences, NaN and Infinity are not accepted. The JSON Schema assists generation; the app additionally checks total record count, normalized tags, duplicate keys, and goal references.

## Linking a task to an existing goal

After saving a receipt, the agent can use its returned goal ID in a later bundle:

```json
{
  "format": "dayboard-agent",
  "version": 1,
  "import_id": "planner:2027-01-02:follow-up-001",
  "tasks": [
    {"key": "follow-up", "title": "Review the next milestone", "goal_id": "PASTE_THE_REAL_GOAL_ID_FROM_RECEIPT"}
  ]
}
```

Replace the placeholder before importing. The app validates that the goal actually exists. For an independent task, omit both goal fields.

## Receipt and safe retries

A successful first import returns a plain, saveable JSON receipt:

```json
{
  "format": "dayboard-agent-receipt",
  "version": 1,
  "import_id": "planner:2027-01-01:workspace-review-001",
  "source": "personal-planner",
  "created": true,
  "goals": {"workspace": "DATABASE_ALLOCATED_GOAL_ID"},
  "tasks": {"review": "DATABASE_ALLOCATED_TASK_ID", "backup": "ANOTHER_TASK_ID"}
}
```

- IDs shown above are placeholders; real IDs are allocated by the database. Do not generate or assume their format.
- Retry the **same file with the same `import_id`** after a crash, lost receipt, cancelled receipt save, or uncertain UI result. The stored receipt returns the same mappings with `created: false`.
- Whitespace and JSON object-property order do not affect replay detection. Array order, text, explicit defaults, and other payload changes do. Reusing an already committed `import_id` with changed content is rejected; assign a new ID to genuinely new work.
- Repeated titles under a **different** `import_id` are new records. This protocol does not deduplicate by title or across independently named requests. Reusing a goal key in another bundle creates a new goal; use its actual `goal_id` to refer to an existing one.
- A schema error or missing goal creates nothing. A persistence failure during the batch creates none of its records. If the commit succeeded but the subsequent UI refresh failed, retrying the same ID retrieves the receipt instead of duplicating the work.
- Replay receipts are local to the workspace and included in full workspace backups. Old backups without receipts cannot prove that a prior import occurred. Do not delete receipt records to save a little space.
- Use one app window per local desktop workspace. There is no distributed multi-writer or cross-device exactly-once guarantee.

## Agent instruction template

> Produce only a UTF-8 JSON object conforming to `docs/agent-bundle.schema.json`. Use format `dayboard-agent`, version 1, and a stable namespaced import_id for this request. Create goals only when grouping is useful. Use goal_key for goals in this bundle and only known receipt IDs for existing goals. All tasks start New; checklist items are strings. Do not include status, timestamps, commands, credentials or unsupported fields. Keep retries byte-for-byte equivalent where possible. Give the user the file for review in Backup → Open agent integrations; ask them to return the import receipt. Never write Dayboard database files directly.

This is an application data format, not a code execution facility. Descriptions and notes are treated as text. Any automation that uploads files, edits existing tasks, or runs without user review would require a separate, explicitly designed integration; it is not enabled by this document.
