# asa

> **Archived.** Asana proved insufficient for my task management needs — I'm moving to [Vikunja](https://vikunja.io). This project is open-sourced as-is because the existing Asana CLI tooling ecosystem is weak, especially around **local file attachment uploads** (the official SDK's multipart is broken, the MCP server can't do it, and third-party CLIs skip it entirely). If you need a working Asana CLI with reliable attachment support, this is it.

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
asa task list PROJECT    # List tasks in a project
asa task list PROJECT --by-section  # Tasks grouped by section
asa task create --name "Fix the thing" --project "Household Tasks" --section "Do Now"
asa attach add TASK_GID --file ./report.pdf
```

## Commands

| Command | Description |
|---------|-------------|
| `asa auth login` | Save your Asana PAT (interactive or `--token`) |
| `asa auth status` | Verify authentication and show user info |
| `asa projects` | List all projects in your workspace |
| `asa sections PROJECT` | List sections in a project (name or GID) |
| `asa task list PROJECT` | List tasks in a project |
| `asa task list PROJECT --by-section` | List tasks grouped by section (accurate triage view) |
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

### Note on `--by-section`

When building a triage view (especially for "My Tasks"), use `--by-section` instead of the flat list. The Asana API's `assignee_status` field on the user task list endpoint does not reflect actual section placement — an agent that trusts it will misclassify tasks. `--by-section` fetches tasks per section for an accurate picture.

## Why

The official Asana Python SDK is auto-generated from OpenAPI and handles most operations well, but its multipart file upload is unreliable for local files. Existing third-party CLIs (`asana-cli`, `py-asana-cli`) lack attachment support entirely. The Asana MCP server can't upload attachments or move tasks between sections.

`asa` uses the SDK for everything it does well and raw `requests` for attachments.

## Status

**Archived** (`v0.3.0-alpha`) — all core commands are implemented and tested (63 tests passing). The CLI is functional and has been used in production agent workflows. Search requires an Asana Premium subscription.

This project is no longer actively maintained. Bug reports and PRs are welcome but may not be addressed promptly.

## License

MIT
