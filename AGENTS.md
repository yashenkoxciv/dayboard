# Dayboard external planning agents

To create goals and tasks for the app owner, use the versioned **create-only JSON bundle** documented in [docs/AGENT_INTEGRATION.md](docs/AGENT_INTEGRATION.md).

- Schema: [docs/agent-bundle.schema.json](docs/agent-bundle.schema.json)
- Starter file: [docs/examples/agent-bundle.json](docs/examples/agent-bundle.json)
- Submit by file or pasted JSON through **Backup → Open agent integrations**. The user reviews and explicitly confirms creation.
- Keep a stable, namespaced `import_id` for retries; never change content under an already committed ID.
- Goals and checklists are optional. Use `goal_key` within a bundle and known `goal_id` values from receipts for existing goals.
- Read the returned receipt to learn allocated IDs. Do not guess IDs or treat goal titles as IDs.
- All tasks begin New, checklist entries are unchecked strings, and timestamps come from the app.
- Do not directly modify local database files, manufacture backup archives, or assume an HTTP/MCP/CLI server or watched inbox exists.

Storage/scale notes for code-maintenance agents: [docs/LOCAL_STORAGE.md](docs/LOCAL_STORAGE.md). Preserve the `dayboard` database name, existing IDs, record-based persistence, bounded rendering, and backward-compatible backups.
