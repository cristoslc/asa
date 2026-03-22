---
title: "Task CRUD Commands"
artifact: SPEC-002
track: deliverable
status: Complete
author: cristos
created: 2026-03-22
last-updated: 2026-03-22
parent-epic: EPIC-001
depends-on-artifacts:
  - SPEC-001
success-criteria:
  - "Full CRUD lifecycle works end-to-end: create, list, get, update, delete"
  - "All commands support `--json` flag for machine-parseable output"
  - "`asa task create` supports `--name`, `--project`, `--section`, `--assignee`, `--due`, `--notes`"
---

# Task CRUD Commands

## Goal / Objective

Implement the core task management commands that form the primary interface for agent interaction with Asana. This is the most-used command group and must cover the full create-read-update-delete lifecycle.

## Implementation Details

### Files to create

- **`src/asa/tasks.py`** -- Click group registered under `asa task` with the following subcommands:

  - `asa task list --project PROJECT` -- List tasks in a project. Returns compact one-line-per-task output by default.
  - `asa task get TASK_GID` -- Show full details of a single task.
  - `asa task create --name NAME --project PROJECT [--section SECTION] [--assignee ASSIGNEE] [--due DATE] [--notes NOTES]` -- Create a new task. `--name` and `--project` are required. If `--section` is provided, add task to that section after creation.
  - `asa task update TASK_GID [--name] [--assignee] [--due] [--notes] [--completed]` -- Update one or more fields on an existing task. `--completed` is a boolean flag.
  - `asa task delete TASK_GID` -- Delete a task (with confirmation prompt, skippable with `-f`/`--force`).

### Key design decisions

- All commands accept `--json` flag. When set, output the full API response dict as JSON. When unset, use compact format.
- `--project` and `--section` accept GIDs initially. Name-based lookup wired in SPEC-005.
- `--due` accepts ISO date strings (YYYY-MM-DD).
- `--completed` on update is a flag (`--completed` / `--no-completed`) to mark/unmark task completion.
- Delete requires confirmation by default to prevent accidents; `--force` skips it.

## Acceptance Tests

- `test_task_list_returns_tasks` -- Mocked project tasks response, verify compact output format.
- `test_task_list_json` -- Same with `--json`, verify JSON output.
- `test_task_get_shows_details` -- Mocked single task, verify fields displayed.
- `test_task_create_minimal` -- Create with just `--name` and `--project`, verify API call.
- `test_task_create_full` -- Create with all optional fields, verify API call includes them.
- `test_task_update_single_field` -- Update just `--name`, verify only name sent to API.
- `test_task_update_completed` -- Mark task as completed, verify `completed: true` sent.
- `test_task_delete_with_confirm` -- Delete with confirmation, verify API call.
- `test_task_delete_force` -- Delete with `--force`, skip confirmation.

## Dependencies

- SPEC-001 (client wrapper and auth)

## Lifecycle

| Phase | Date | Commit | Notes |
|-------|------|--------|-------|
| Proposed | 2026-03-22 | -- | Initial creation |
| Complete | 2026-03-22 | -- | Transitioned to Complete |
