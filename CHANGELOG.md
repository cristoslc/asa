# Changelog

## v0.2.0-alpha (2026-03-22)

### Features

**SDK migration** — all API calls now go through the official Asana Python
SDK (`TasksApi`, `ProjectsApi`, `SectionsApi`, `StoriesApi`, `UsersApi`)
instead of raw `requests`. Only attachment file uploads and the auth status
check retain direct HTTP calls — the SDK's multipart upload remains broken,
and auth is a simple one-off.

- Client wrapper exposes typed helpers: `get_tasks_api()`,
  `get_projects_api()`, `get_sections_api()`, `get_stories_api()`,
  `get_users_api()`
- Net reduction of ~180 lines — SDK calls are more concise than raw requests
- README install instructions now use the remote GitHub URL

### Supporting Changes

- EPIC-002 (Migrate to Asana SDK) completed with retrospective

## v0.1.0-alpha (2026-03-22)

First alpha release of the Asana CLI.

### Features

**Complete CLI for Asana task management** — full implementation covering
auth, task CRUD, section management, comments, attachments, search, and
name-based lookup. All commands produce compact tab-separated output by
default and accept `--json` for machine-parseable output.

- **Auth:** PAT-based authentication with per-project token overrides
  (`.asa-token` in cwd takes precedence over `~/.asa-token`)
- **Task CRUD:** list, get, create, update, delete with full field support
  including `--completed`/`--no-completed` toggling
- **Sections and projects:** list sections, list projects, move tasks
  between sections, place tasks in sections at creation time
- **Comments:** add and list task comments (plain text)
- **Attachments:** local file upload via raw `requests` (bypasses the
  SDK's broken multipart), URL attachments, and listing
- **Search:** workspace-level text search with project, assignee, and
  completion filters (requires Asana Premium)
- **Name lookup:** case-insensitive name-to-GID resolution with local
  JSON cache (`~/.asa-cache.json`) — use project and section names
  anywhere GIDs are accepted
- **Packaging:** `uv tool install .` produces a working `asa` binary

### Roadmap

- VISION-001 (Unified Asana CLI), INITIATIVE-001 (Core CLI Development),
  and EPIC-001 (v1 Core CLI) with 6 supporting specs — all completed
