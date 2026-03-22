---
title: "Search and Name Lookup"
artifact: SPEC-005
track: deliverable
status: Complete
author: cristos
created: 2026-03-22
last-updated: 2026-03-22
parent-epic: EPIC-001
depends-on-artifacts:
  - SPEC-001
  - SPEC-002
  - SPEC-003
success-criteria:
  - "`asa search QUERY` returns matching tasks"
  - "Name-based lookup resolves human-readable project/section names to GIDs"
  - "Cache persists to `~/.asa-cache.json` and can be cleared with `asa cache clear`"
  - "All commands that accept project/section args work with names, not just GIDs"
  - "All commands support `--json` flag"
---

# Search and Name Lookup

## Goal / Objective

Add task search and a name-based lookup layer so agents and users can refer to projects and sections by human-readable names instead of opaque GIDs. A local JSON cache avoids redundant API calls for name resolution.

## Implementation Details

### Files to create

- **`src/asa/search.py`** -- Click commands:
  - `asa search QUERY [--project PROJECT] [--assignee ASSIGNEE] [--completed/--no-completed]` -- Search tasks in the workspace using the Asana search API (`workspaces/{gid}/tasks/search`). Supports text query plus optional filters. Compact output: same as `task list`.

- **`src/asa/cache.py`** -- Cache module and commands:
  - `CacheStore` class: reads/writes `~/.asa-cache.json`. Structure: `{"projects": {"name": "gid", ...}, "sections": {"project_gid:name": "gid", ...}}`.
  - `resolve_project(name_or_gid) -> gid` -- If arg is all digits, return as-is. Otherwise, try cache lookup (case-insensitive substring match). On miss, fetch from API, populate cache, return.
  - `resolve_section(name_or_gid, project_gid) -> gid` -- Same pattern for sections within a project.
  - `asa cache clear` -- Delete `~/.asa-cache.json`.

### Files to modify

- **`src/asa/tasks.py`** -- Replace raw GID usage for `--project` and `--section` with `resolve_project()` / `resolve_section()` calls.
- **`src/asa/sections.py`** -- Replace raw GID usage for the `PROJECT` argument with `resolve_project()`.
- **`src/asa/cli.py`** -- Register `search` and `cache` command groups.

### Key design decisions

- Cache is a flat JSON file, not SQLite. Simple and inspectable.
- Fuzzy matching is case-insensitive substring, not full fuzzy (no external deps like `fuzzywuzzy`). If multiple matches, print candidates and ask user to be more specific.
- Cache is populated lazily on first lookup miss, not eagerly on startup.
- GID detection heuristic: if the string is all digits, treat as GID. Otherwise, treat as name.
- Search uses the workspace search API, which requires workspace GID (auto-detected from /users/me).

## Acceptance Tests

- `test_search_basic` -- Mocked search response, verify results displayed.
- `test_search_with_filters` -- Search with `--project` and `--completed`, verify API params.
- `test_resolve_project_gid_passthrough` -- All-digit string returned as-is.
- `test_resolve_project_name_cache_hit` -- Name found in cache, no API call made.
- `test_resolve_project_name_cache_miss` -- Name not in cache, API called, cache updated.
- `test_resolve_project_ambiguous` -- Multiple substring matches, error with candidates listed.
- `test_cache_clear` -- Verify file deleted.
- `test_task_list_with_project_name` -- `asa task list --project "My Project"` resolves name before API call.

## Dependencies

- SPEC-001 (client wrapper)
- SPEC-002 (task commands to retrofit)
- SPEC-003 (section commands to retrofit)

## Lifecycle

| Phase | Date | Commit | Notes |
|-------|------|--------|-------|
| Proposed | 2026-03-22 | -- | Initial creation |
| Complete | 2026-03-22 | -- | Transitioned to Complete |
