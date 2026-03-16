# asa

A CLI for Asana, built for agents and humans.

Replaces fragmented Asana integrations (MCP servers, scattered curl+PAT patterns) with a single tool that covers task CRUD, section management, comments, search, and — critically — local file attachment uploads.

## Install

```bash
uv tool install .
```

## Quick Start

```bash
asa auth login          # Store your Asana PAT
asa projects            # List your projects
asa task list            # List tasks
asa task create --name "Fix the thing" --project "Household Tasks" --section "Do Now"
asa attach TASK_GID --file ./report.pdf
```

## Why

The official Asana Python SDK is auto-generated from OpenAPI and handles most operations well, but its multipart file upload is unreliable for local files. Existing third-party CLIs (`asana-cli`, `py-asana-cli`) lack attachment support entirely. The Asana MCP server can't upload attachments or move tasks between sections.

`asa` uses the SDK for everything it does well and raw `requests` for attachments.

## Status

Under development. See [VISION-001](docs/vision/Proposed/(VISION-001)-Unified-Asana-CLI/(VISION-001)-Unified-Asana-CLI.md) and [EPIC-001](docs/epic/Proposed/(EPIC-001)-v1-Core-CLI/(EPIC-001)-v1-Core-CLI.md).

## License

MIT
