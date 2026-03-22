---
title: "Client Wrapper SDK Helpers"
artifact: SPEC-007
track: deliverable
status: Complete
author: cristos
created: 2026-03-22
last-updated: 2026-03-22
parent-epic: EPIC-002
depends-on-artifacts: []
success-criteria:
  - "client.py exposes get_tasks_api(), get_projects_api(), get_sections_api(), get_stories_api(), get_users_api() helper functions"
  - "Each helper returns the correct SDK API class instance with the token configured"
  - "Existing get_client() function continues to work for modules that still need raw access"
---

# Client Wrapper SDK Helpers

## Goal / Objective

Extend `client.py` with helper functions that return typed Asana SDK API instances. This is the foundation layer for the SDK migration -- all command modules will call these helpers instead of constructing their own requests. The helpers centralize token configuration and API class instantiation so each command module gets a ready-to-use, correctly authenticated API object.

## Implementation Details

### Files to modify

- **`src/asa/client.py`** -- Add the following functions:

  - `get_tasks_api() -> asana.TasksApi` -- Returns a TasksApi instance backed by the configured ApiClient.
  - `get_projects_api() -> asana.ProjectsApi` -- Returns a ProjectsApi instance.
  - `get_sections_api() -> asana.SectionsApi` -- Returns a SectionsApi instance.
  - `get_stories_api() -> asana.StoriesApi` -- Returns a StoriesApi instance.
  - `get_users_api() -> asana.UsersApi` -- Returns a UsersApi instance.

### Key design decisions

- Each helper calls `get_client()` internally to get the configured `ApiClient`, then wraps it in the appropriate API class. This keeps token resolution in one place.
- Helpers are module-level functions (not methods on a class) to match the existing `get_client()` pattern.
- The existing `get_client()` function is preserved unchanged -- `attachments.py` and `auth.py` still need the raw client/token for direct `requests` calls.
- No caching of API instances at the module level. Each call creates a fresh instance. This keeps things simple and avoids stale-state bugs. If performance becomes an issue, caching can be added later.

### SDK API class patterns

The SDK v5.2+ uses this instantiation pattern:

```python
import asana

config = asana.Configuration()
config.access_token = token
api_client = asana.ApiClient(config)

tasks_api = asana.TasksApi(api_client)
```

The helpers encapsulate this so callers just do:

```python
from asa.client import get_tasks_api
api = get_tasks_api()
api.get_tasks({"project": gid}, opt_fields=["gid", "name"])
```

## Acceptance Tests

- `test_get_tasks_api_returns_tasks_api` -- Verify return type is `asana.TasksApi` with token configured.
- `test_get_projects_api_returns_projects_api` -- Verify return type is `asana.ProjectsApi`.
- `test_get_sections_api_returns_sections_api` -- Verify return type is `asana.SectionsApi`.
- `test_get_stories_api_returns_stories_api` -- Verify return type is `asana.StoriesApi`.
- `test_get_users_api_returns_users_api` -- Verify return type is `asana.UsersApi`.
- `test_helpers_use_token_from_get_client` -- Mock token file, verify the API instance's underlying client has the correct access token.

## Dependencies

- `asana` Python SDK (v5.2+) -- already installed

## Lifecycle

| Phase | Date | Commit | Notes |
|-------|------|--------|-------|
| Proposed | 2026-03-22 | -- | Initial creation |
| Complete | 2026-03-22 | bfd95ed | All commands migrated to SDK |
