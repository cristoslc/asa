---
title: "SDK Client Wrapper and Auth"
artifact: SPEC-001
track: deliverable
status: Complete
author: cristos
created: 2026-03-22
last-updated: 2026-03-22
parent-epic: EPIC-001
depends-on-artifacts: []
success-criteria:
  - "`asa auth login` saves PAT token to `~/.asa-token`"
  - "`asa auth status` validates token and shows user info from /users/me"
  - "Client wrapper reads token from `.asa-token` (cwd first, then home) and returns configured Asana client"
---

# SDK Client Wrapper and Auth

## Goal / Objective

Establish the foundational CLI entry point and authentication layer. This spec creates the root Click group, a thin SDK client wrapper with token resolution, and the `auth` subcommands. Every subsequent spec depends on this one.

## Implementation Details

### Files to create

- **`src/asa/client.py`** -- Thin wrapper around `asana.Client`.
  - `get_client() -> asana.Client` function.
  - Token resolution order: `.asa-token` in cwd, then `~/.asa-token`.
  - Raises a clear error if no token file found.
  - Configures client with PAT auth header.

- **`src/asa/cli.py`** -- Root Click group.
  - `@click.group()` named `asa`.
  - Registers `auth` subgroup (and later, other command groups).

- **`src/asa/auth.py`** -- Auth commands.
  - `asa auth login` -- Prompts for PAT (via `click.prompt`, hidden input), writes to `~/.asa-token` with `0600` permissions.
  - `asa auth status` -- Reads token via `get_client()`, calls `/users/me`, prints user name/email/workspace or error.

### Key design decisions

- Token stored as plain text file (one line, stripped). Simple and `cat`-able for debugging.
- File permissions set to `0600` on write to prevent other users from reading.
- cwd-first resolution allows per-project token overrides without touching home directory.
- No keychain integration in v1 (out of scope per EPIC-001).

## Acceptance Tests

- `test_client_reads_cwd_token_first` -- When both `.asa-token` and `~/.asa-token` exist, cwd wins.
- `test_client_falls_back_to_home` -- When only `~/.asa-token` exists, it is used.
- `test_client_raises_on_missing_token` -- Clear error when no token file found.
- `test_auth_login_saves_token` -- CLI runner: `asa auth login` with input writes file with correct permissions.
- `test_auth_status_success` -- Mocked API returns user info, output contains name/email.
- `test_auth_status_invalid_token` -- Mocked 401 response, output shows auth error.

## Dependencies

- `asana` Python SDK (v5.2+)
- `click` (v8.1+)

## Lifecycle

| Phase | Date | Commit | Notes |
|-------|------|--------|-------|
| Proposed | 2026-03-22 | -- | Initial creation |
| Complete | 2026-03-22 | -- | Transitioned to Complete |
