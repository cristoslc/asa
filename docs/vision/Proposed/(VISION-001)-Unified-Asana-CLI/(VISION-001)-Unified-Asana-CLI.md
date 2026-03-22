---
title: "Unified Asana CLI"
artifact: VISION-001
track: standing
status: Proposed
product-type: personal
author: cristos
created: 2026-03-15
last-updated: 2026-03-15
priority-weight: high
depends-on-artifacts: []
evidence-pool: ""
---

# Unified Asana CLI

## Target Audience

AI agents (Claude Code, other LLM-driven workflows) and the human operator who manages them. The primary consumer is an agent that needs to create tasks, move them between Eisenhower sections, attach files, and add comments — all non-interactively via CLI flags.

## Value Proposition

One tool, one auth mechanism, one command surface for every Asana operation an agent or human needs. No more choosing between MCP tools and curl patterns, no more copy-pasting PAT snippets into skill files, no more discovering that the operation you need isn't exposed by the integration you're using.

## Problem Statement

Asana integration in agent-driven projects is fragmented:

1. The official Asana MCP server handles task CRUD via OAuth but cannot upload attachments or move tasks between sections.
2. PAT + curl patterns fill the gaps but must be copy-pasted into every skill that needs them.
3. The official Asana Python SDK's auto-generated multipart handling is unreliable for local file uploads.
4. No existing third-party CLI covers all three: task management, section moves, and attachment uploads.

Agents must know which mechanism to use for which operation. This is the single largest source of Asana integration bugs.

## Existing Landscape

- **Asana MCP** (mcp.asana.com/sse) — good coverage for task CRUD, missing section moves and attachments
- **asana-cli** (PyPI) — abandoned since 2017, can't create tasks
- **py-asana-cli** (PyPI) — released Jan 2026, no public repo, no attachment support
- **Official Asana Python SDK** (v5.2.2) — full API coverage but unreliable multipart file uploads
- **Raw curl** — works for everything but requires boilerplate and PAT management in every callsite

## Build vs. Buy

Tier 3: build from scratch. No existing solution covers the full surface (especially local file attachments). The SDK gets us 90% of the way — we wrap it with Click for the CLI and use raw `requests` for the one thing the SDK can't do reliably.

## Maintenance Budget

Low. The Asana REST API is stable and versioned. The CLI is a thin wrapper — no business logic, no state beyond a cached project/section list. Expected maintenance: version bumps when the SDK updates, occasional new subcommands.

## Success Metrics

1. Every Asana operation in the HouseOps project can be performed with a single `asa` command
2. No skill file contains raw curl patterns or MCP tool references for Asana
3. `asa attach TASK_GID --file local.pdf` works reliably on the first attempt
4. An agent given the command reference can use `asa` without additional context

## Non-Goals

- GUI or TUI interface
- Multi-workspace management (single workspace is sufficient)
- Webhooks, events, or real-time sync
- Replacing the Asana web/mobile UI for human daily use
- Publishing as a general-purpose tool (personal product; PyPI publishing is a convenience, not a goal)

## Lifecycle

| Phase | Date | Commit | Notes |
|-------|------|--------|-------|
| Proposed | 2026-03-15 | — | Initial creation |
