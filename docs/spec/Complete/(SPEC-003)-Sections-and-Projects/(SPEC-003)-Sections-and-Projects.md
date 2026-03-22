---
title: "Sections and Projects"
artifact: SPEC-003
track: deliverable
status: Complete
author: cristos
created: 2026-03-22
last-updated: 2026-03-22
parent-epic: EPIC-001
depends-on-artifacts:
  - SPEC-001
  - SPEC-002
success-criteria:
  - "`asa sections PROJECT` lists all sections in a project"
  - "`asa task move TASK_GID --section SECTION_GID` moves a task to the specified section"
  - "`--section` on `asa task create` places the task in the correct section"
  - "All commands support `--json` flag"
---

# Sections and Projects

## Goal / Objective

Add section and project listing commands, plus the ability to move tasks between sections. This enables board-style workflow management where tasks flow through columns (sections) within a project.

## Implementation Details

### Files to create

- **`src/asa/sections.py`** -- Click commands:
  - `asa sections PROJECT` -- List all sections in a project. Compact output: `GID  name`.
  - `asa task move TASK_GID --section SECTION_GID` -- Move a task to a section using the `addTask` endpoint on the section resource.

- **`src/asa/projects.py`** -- Click commands:
  - `asa projects` -- List all projects in the user's default workspace. Compact output: `GID  name`.

### Files to modify

- **`src/asa/tasks.py`** -- Wire the `--section` option on `asa task create` to call `sections.addTask()` after task creation, placing the task in the specified section.

- **`src/asa/cli.py`** -- Register `sections`, `projects` commands and the `task move` subcommand.

### Key design decisions

- `asa sections` is a top-level command (not under `task`) because sections are a project-level concept.
- `asa task move` is under the `task` group because it operates on a task.
- Workspace GID for `asa projects` is auto-detected from `/users/me` response (first workspace).
- Section placement on create is a two-step API call (create task, then add to section). This is an Asana API limitation.

## Acceptance Tests

- `test_sections_list` -- Mocked sections response, verify compact output.
- `test_sections_list_json` -- Verify JSON output.
- `test_task_move` -- Mocked addTask call, verify correct section GID used.
- `test_projects_list` -- Mocked projects response, verify compact output.
- `test_task_create_with_section` -- Create task with `--section`, verify both create and addTask API calls made.

## Dependencies

- SPEC-001 (client wrapper)
- SPEC-002 (task commands -- `task move` extends the task group, `--section` modifies task create)

## Lifecycle

| Phase | Date | Commit | Notes |
|-------|------|--------|-------|
| Proposed | 2026-03-22 | -- | Initial creation |
| Complete | 2026-03-22 | -- | Transitioned to Complete |
