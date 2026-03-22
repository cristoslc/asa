---
title: "Migrate Commands to SDK"
artifact: SPEC-008
track: deliverable
status: Complete
author: cristos
created: 2026-03-22
last-updated: 2026-03-22
parent-epic: EPIC-002
depends-on-artifacts:
  - SPEC-007
success-criteria:
  - "tasks.py, sections.py, projects.py, comments.py, and search.py use SDK API classes instead of raw requests"
  - "cache.py uses SDK for project and section fetch calls (workspace lookup fallback may keep requests)"
  - "`import requests` only appears in attachments.py, auth.py, and optionally cache.py"
  - "All 57+ existing tests still pass with updated mocks"
  - "CLI output format and behavior are unchanged"
---

# Migrate Commands to SDK

## Goal / Objective

Migrate all command modules from raw `requests` calls to the typed Asana SDK API classes exposed by SPEC-007's helpers. After this spec, the only modules importing `requests` are `attachments.py` (SDK multipart is broken) and `auth.py` (simple one-off `/users/me` call). CLI behavior, output format, and all existing tests remain unchanged.

## Implementation Details

### Files to modify

- **`src/asa/tasks.py`** -- Replace all `requests.get/post/put/delete` calls with `get_tasks_api()` and `get_sections_api()` methods.
  - `task list` -> `tasks_api.get_tasks({"project": gid}, opt_fields=[...])`
  - `task get` -> `tasks_api.get_task(gid, opt_fields=[...])`
  - `task create` -> `tasks_api.create_task({"data": {...}})`
  - `task update` -> `tasks_api.update_task({"data": {...}}, gid)`
  - `task delete` -> `tasks_api.delete_task(gid)`
  - `task move` -> `sections_api.add_task_for_section(section_gid, {"data": {"task": task_gid}})`

- **`src/asa/sections.py`** -- Replace with `get_sections_api()` methods.
  - `sections list` -> `sections_api.get_sections_for_project(project_gid, opt_fields=[...])`

- **`src/asa/projects.py`** -- Replace with `get_projects_api()` methods.
  - `projects list` -> `projects_api.get_projects({"workspace": ws_gid}, opt_fields=[...])`

- **`src/asa/comments.py`** -- Replace with `get_stories_api()` methods.
  - `comment add` -> `stories_api.create_story_for_task(task_gid, {"data": {"text": text}})`
  - `comment list` -> `stories_api.get_stories_for_task(task_gid, opt_fields=[...])`

- **`src/asa/search.py`** -- Replace with `get_tasks_api()` search method.
  - `search` -> `tasks_api.search_tasks_for_workspace(workspace_gid, opts)`

- **`src/asa/cache.py`** -- Replace project and section fetch calls with SDK equivalents.
  - `_get_default_workspace` may keep `requests` as a fallback if simpler.
  - Project list and section list fetches -> `get_projects_api()` and `get_sections_api()`.

- **`src/asa/attachments.py`** -- NO CHANGES. Stays on raw `requests`.
- **`src/asa/auth.py`** -- NO CHANGES. Stays on raw `requests`.

### Test migration strategy

- Replace `@patch("asa.tasks.requests.get")` style mocks with `@patch.object(asana.TasksApi, "get_tasks")` or equivalent.
- Mock return values should match SDK response shapes (the SDK returns model objects, not raw dicts -- test mocks should verify the command code handles this correctly).
- If SDK methods return objects with `.to_dict()`, mocks should return objects that behave similarly, or the command code should call `.to_dict()` where needed.
- Run full test suite after each module migration to catch regressions incrementally.

### Key design decisions

- Migrate one module at a time and run tests between each to catch issues early.
- Response shape differences between raw JSON and SDK model objects will be handled in each module -- the SDK may return attribute-access objects instead of dicts, so code that does `response["gid"]` may need to become `response.gid` or `response["gid"]` depending on SDK behavior.
- `opt_fields` parameter usage follows SDK conventions: pass as a keyword argument to each API method.
- Error handling: SDK raises `asana.rest.ApiException` instead of HTTP status codes. Each module must catch these and produce the same user-facing error messages as before.

### Migration order

1. `projects.py` -- simplest, single API call
2. `sections.py` -- single API call
3. `comments.py` -- two API calls, straightforward
4. `tasks.py` -- most complex, multiple operations
5. `search.py` -- single call but complex parameter mapping
6. `cache.py` -- internal calls, may need workspace lookup fallback

## Acceptance Tests

All existing tests must continue to pass with updated mocks. No new user-facing behavior is added, so no new acceptance tests are needed beyond verifying the mock updates work correctly. Specifically:

- All `test_task_*` tests pass with SDK mocks
- All `test_section_*` tests pass with SDK mocks
- All `test_project_*` tests pass with SDK mocks
- All `test_comment_*` tests pass with SDK mocks
- All `test_search_*` tests pass with SDK mocks
- All `test_cache_*` tests pass with SDK mocks
- `test_attach_*` tests remain unchanged (still using requests mocks)
- `test_auth_*` tests remain unchanged (still using requests mocks)

## Dependencies

- SPEC-007 (client wrapper SDK helpers must be implemented first)
- `asana` Python SDK (v5.2+) -- already installed

## Lifecycle

| Phase | Date | Commit | Notes |
|-------|------|--------|-------|
| Proposed | 2026-03-22 | -- | Initial creation |
| Complete | 2026-03-22 | bfd95ed | All commands migrated to SDK |
