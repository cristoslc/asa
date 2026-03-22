---
title: "Migrate to Asana SDK"
artifact: EPIC-002
track: container
status: Complete
author: cristos
created: 2026-03-22
last-updated: 2026-03-22
parent-vision: VISION-001
parent-initiative: INITIATIVE-001
success-criteria:
  - "All API calls except file uploads go through the official Asana Python SDK"
  - "`import requests` only appears in attachments.py and auth.py"
  - "All 57+ existing tests still pass after migration"
depends-on-artifacts:
  - EPIC-001
addresses: []
evidence-pool: ""
---

# Migrate to Asana SDK

## Goal / Objective

Replace raw `requests` calls with the official Asana Python SDK (`asana` v5.2+) everywhere except attachment file uploads (where the SDK's multipart handling is broken). The v1 CLI (EPIC-001) shipped with all API calls using `requests` directly despite importing the SDK for client configuration. This epic corrects that drift by wiring every command module through typed SDK API classes, improving type safety, reducing boilerplate, and aligning with the original design intent.

## Scope Boundaries

**In scope:**
- Add SDK helper functions to `client.py` that return typed API instances (`TasksApi`, `ProjectsApi`, `SectionsApi`, `StoriesApi`, `UsersApi`)
- Migrate `tasks.py` from raw requests to `TasksApi` + `SectionsApi`
- Migrate `sections.py` from raw requests to `SectionsApi`
- Migrate `projects.py` from raw requests to `ProjectsApi`
- Migrate `comments.py` from raw requests to `StoriesApi`
- Migrate `search.py` from raw requests to `TasksApi.search_tasks_for_workspace`
- Migrate cache.py internal API calls (project/section fetches) to SDK
- Update all test mocks to target SDK classes instead of `requests`

**Out of scope:**
- `attachments.py` -- stays on raw `requests` (SDK multipart is broken)
- `auth.py` -- stays on raw `requests` for `/users/me` (simple one-off validation)
- Adding new commands or features
- Changing CLI behavior or output formats
- Upgrading the Asana SDK beyond v5.2

## Child Specs

| Spec | Title | Status | Depends On |
|------|-------|--------|------------|
| SPEC-007 | Client Wrapper SDK Helpers | Proposed | -- |
| SPEC-008 | Migrate Commands to SDK | Proposed | SPEC-007 |

## Key Dependencies

- Official Asana Python SDK (`asana>=5.2`) -- already in project dependencies
- EPIC-001 complete (all commands exist and have tests)

## Lifecycle

| Phase | Date | Commit | Notes |
|-------|------|--------|-------|
| Proposed | 2026-03-22 | -- | Initial creation |
| Complete | 2026-03-22 | bfd95ed | All commands migrated to SDK |

## Retrospective

### What went well
- SDK migration was clean — the SDK returns plain dicts, matching the existing data shape from raw requests
- All 62 tests pass after migration with updated mocks
- `requests` import now confined to only attachments.py and auth.py as intended

### What could be improved
- The initial implementation should have used the SDK from the start rather than requiring a follow-up epic
- SDK calling convention (positional opts dict, body-then-gid parameter order) is unintuitive and needed exploration

### Decisions made
- Keep auth.py using raw requests — it's a simple /users/me call that doesn't benefit from SDK wrapping
- Keep attachments.py using raw requests — the SDK's multipart upload is confirmed broken
