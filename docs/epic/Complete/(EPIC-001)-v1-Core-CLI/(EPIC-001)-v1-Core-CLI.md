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
| Complete | 2026-03-22 | -- | Transitioned to Complete |
