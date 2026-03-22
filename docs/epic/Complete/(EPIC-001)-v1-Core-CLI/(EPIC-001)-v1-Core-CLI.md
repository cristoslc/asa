---
title: "v1 Core CLI"
artifact: EPIC-001
track: container
status: Complete
author: cristos
created: 2026-03-15
last-updated: 2026-03-22
parent-vision: VISION-001
parent-initiative: INITIATIVE-001
success-criteria:
  - "`asa auth login` + `asa auth status` work end-to-end"
  - "`asa task create --name '...' --project '...' --section '...'` creates and places a task in one command"
  - "`asa attach TASK_GID --file /path/to/file.pdf` uploads a local file reliably"
  - "`asa task list`, `asa search`, `asa sections`, `asa projects` return compact agent-friendly output"
  - "Name-based lookup resolves project and section names to GIDs with caching"
  - "All commands support `--json` for machine-parseable output"
  - "`uv tool install .` produces a working `asa` binary"
depends-on-artifacts: []
addresses: []
evidence-pool: ""
---

# v1 Core CLI

## Goal / Objective

Deliver a complete, installable CLI that covers every Asana operation needed by the HouseOps agent ecosystem: auth, task CRUD, section moves, comments, search, attachment uploads, and name-based lookup. This is the full v1 — after this epic, the HouseOps migration (drop MCP, create asana skill) can proceed.

## Scope Boundaries

**In scope:**
- Auth: PAT storage in `.asa-token`, login/status commands
- Task CRUD: list, get, create, update, delete
- Section moves: `task move` + placement at creation time via `--section`
- Comments: add, list
- Attachments: local file upload (raw requests), URL attachment (SDK), list
- Search: text search with project/assignee/completion filters
- Name-based lookup: fuzzy match project/section names, local cache, `cache clear`
- Output: compact one-line-per-item default, `--json` flag everywhere
- Project structure: Click groups, SDK client wrapper, hatch packaging

**Out of scope:**
- macOS Keychain auth (roadmap, not v1)
- Subtask management
- Follower/dependency management
- Webhooks/events
- Multi-workspace switching
- HouseOps migration (separate work, depends on this epic completing)

## Child Specs

| Spec | Title | Status | Depends On |
|------|-------|--------|------------|
| SPEC-001 | SDK Client Wrapper and Auth | Complete | -- |
| SPEC-002 | Task CRUD Commands | Complete | SPEC-001 |
| SPEC-003 | Sections and Projects | Complete | SPEC-001, SPEC-002 |
| SPEC-004 | Comments and Attachments | Complete | SPEC-001 |
| SPEC-005 | Search and Name Lookup | Complete | SPEC-001, SPEC-002, SPEC-003 |
| SPEC-006 | Output Formatting and Packaging | Complete | SPEC-001 through SPEC-005 |

## Key Dependencies

- Official Asana Python SDK (v5.2+) — core API client
- Click (v8.1+) — CLI framework
- `requests` library — attachment upload bypass for SDK's broken multipart
- A valid Asana PAT for the target workspace

## Lifecycle

| Phase | Date | Commit | Notes |
|-------|------|--------|-------|
| Proposed | 2026-03-15 | — | Initial creation |
| Complete | 2026-03-22 | 9ecdb5a | All 6 specs implemented, 57 tests passing |

## Retrospective

### What went well

- **Decomposition paid off.** Breaking the epic into 6 focused specs with clear dependency ordering made autonomous implementation straightforward — each spec built cleanly on the prior one.
- **TDD approach.** Writing tests first for each spec caught design issues early (e.g., mock isolation for the cache layer) and gave confidence to refactor output formatting in SPEC-006 without breaking anything.
- **Bypassing the SDK for attachments.** The decision to use raw `requests` for file uploads (documented in the epic scope) was validated — it worked on first try. The SDK's auto-generated code would have been a debugging sink.
- **Name-based lookup.** Adding the cache/resolution layer in SPEC-005 and retrofitting all prior commands was clean because the interface boundary (resolve_project/resolve_section) was narrow and well-defined.
- **Incremental commits.** Pushing after each spec completion gave visible progress and safe rollback points.

### What could be improved

- **Search requires Asana Premium.** The workspace search API (`/workspaces/{gid}/tasks/search`) returns 402 on free workspaces. This wasn't discovered until live testing. The search command works correctly but is gated by the Asana subscription tier. Consider documenting this limitation or adding a fallback (client-side filter over task list).
- **SDK mostly unused.** We imported `asana>=5.2` as a dependency but only use it for `ApiClient` configuration in `client.py`. All actual API calls go through `requests` directly. Consider dropping the `asana` dependency to reduce install size, or using it more for type safety.
- **Test isolation for cache.** The name-lookup cache tests required careful mock setup because `resolve_project` creates its own `CacheStore` internally. A dependency-injection pattern (passing cache explicitly) would have simplified testing — this was partially added but not fully consistent.

### Decisions made

- **Raw requests over SDK**: Used `requests` for all API calls, not just attachments. The SDK's auto-generated interface was complex and poorly documented for the v5.2 API version.
- **Tab-separated output**: Chose `\t` separators in compact mode for easy `cut`/`awk` parsing by agents. This is a deliberate deviation from space-separated output in early specs.
- **Flat JSON cache**: `~/.asa-cache.json` stores project and section name→GID mappings. Simple, inspectable, no external dependencies.
- **No confirmation on search/list**: Destructive operations (delete) require confirmation; read-only operations do not.
