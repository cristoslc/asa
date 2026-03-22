# asa

A CLI for Asana, built for agents and humans.

Replaces fragmented Asana integrations (MCP servers, scattered curl+PAT patterns) with a single tool that covers task CRUD, section management, comments, search, and — critically — local file attachment uploads.

## Install

```bash
uv tool install git+https://github.com/cristoslc/asa.git
```

Or from a local clone:

```bash
git clone https://github.com/cristoslc/asa.git
uv tool install ./asa
```

## Quick Start

```bash
asa auth login          # Store your Asana PAT
asa projects            # List your projects
asa task list            # List tasks
asa task create --name "Fix the thing" --project "Household Tasks" --section "Do Now"
asa attach TASK_GID --file ./report.pdf
```

## Commands

| Command | Description |
|---------|-------------|
| `asa auth login` | Save your Asana PAT (interactive or `--token`) |
| `asa auth status` | Verify authentication and show user info |
| `asa projects` | List all projects in your workspace |
| `asa sections PROJECT` | List sections in a project (name or GID) |
| `asa task list PROJECT` | List tasks in a project |
| `asa task get TASK_GID` | Show task details |
| `asa task create --name NAME --project PROJECT` | Create a task (supports `--section`, `--assignee`, `--due`, `--notes`) |
| `asa task update TASK_GID` | Update task fields (`--name`, `--completed`, etc.) |
| `asa task move TASK_GID --section SECTION` | Move a task to a section |
| `asa task delete TASK_GID` | Delete a task (with confirmation, or `--force`) |
| `asa comment add TASK_GID --text TEXT` | Add a comment to a task |
| `asa comment list TASK_GID` | List comments on a task |
| `asa attach add TASK_GID --file PATH` | Upload a local file as an attachment |
| `asa attach add TASK_GID --url URL --name NAME` | Attach a URL to a task |
| `asa attach list TASK_GID` | List attachments on a task |
| `asa search QUERY` | Search tasks (supports `--project`, `--assignee`, `--completed`) |
| `asa cache clear` | Clear the name lookup cache |

All commands accept `--json` for machine-parseable output. Project and section arguments accept human-readable names (resolved via a local cache) or GIDs.

## Why

The official Asana Python SDK is auto-generated from OpenAPI and handles most operations well, but its multipart file upload is unreliable for local files. Existing third-party CLIs (`asana-cli`, `py-asana-cli`) lack attachment support entirely. The Asana MCP server can't upload attachments or move tasks between sections.

`asa` uses the SDK for everything it does well and raw `requests` for attachments.

## Status

**Alpha** (`v0.1.0-alpha`) — all core commands are implemented and tested (57 tests passing). The CLI is functional but has not yet been battle-tested in production agent workflows. Search requires an Asana Premium subscription.

See [VISION-001](docs/vision/Proposed/(VISION-001)-Unified-Asana-CLI/(VISION-001)-Unified-Asana-CLI.md) and [EPIC-001](docs/epic/Complete/(EPIC-001)-v1-Core-CLI/(EPIC-001)-v1-Core-CLI.md).

## License

MIT
