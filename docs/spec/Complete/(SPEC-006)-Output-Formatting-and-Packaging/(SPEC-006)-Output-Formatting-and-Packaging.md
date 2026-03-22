---
title: "Output Formatting and Packaging"
artifact: SPEC-006
track: deliverable
status: Complete
author: cristos
created: 2026-03-22
last-updated: 2026-03-22
parent-epic: EPIC-001
depends-on-artifacts:
  - SPEC-001
  - SPEC-002
  - SPEC-003
  - SPEC-004
  - SPEC-005
success-criteria:
  - "All output is compact and agent-friendly by default"
  - "`--json` works on every command"
  - "`uv tool install .` produces a working `asa` binary"
  - "Shared formatting module used consistently across all commands"
---

# Output Formatting and Packaging

## Goal / Objective

Create a shared output formatting module, retrofit all existing commands to use it consistently, and verify the project packages correctly as an installable CLI tool. This is the final polish spec that brings everything together.

## Implementation Details

### Files to create

- **`src/asa/formatting.py`** -- Shared output module:
  - `format_task(task_dict) -> str` -- Compact one-line: `GID  status  name`.
  - `format_project(project_dict) -> str` -- Compact one-line: `GID  name`.
  - `format_section(section_dict) -> str` -- Compact one-line: `GID  name`.
  - `format_comment(story_dict) -> str` -- Compact one-line: `GID  created_at  author  text_preview`.
  - `format_attachment(attachment_dict) -> str` -- Compact one-line: `GID  name  url`.
  - `output(data, json_flag: bool)` -- If `json_flag`, print `json.dumps(data, indent=2)`. Otherwise, call the appropriate formatter.
  - `output_list(items, formatter, json_flag: bool)` -- If `json_flag`, print JSON array. Otherwise, one formatted line per item.

### Files to modify

- **`src/asa/tasks.py`** -- Replace inline formatting with `formatting.format_task` and `output`/`output_list`.
- **`src/asa/projects.py`** -- Replace inline formatting with `formatting.format_project`.
- **`src/asa/sections.py`** -- Replace inline formatting with `formatting.format_section`.
- **`src/asa/comments.py`** -- Replace inline formatting with `formatting.format_comment`.
- **`src/asa/attachments.py`** -- Replace inline formatting with `formatting.format_attachment`.
- **`src/asa/search.py`** -- Use `formatting.format_task` for search results.
- **`pyproject.toml`** -- Verify `[project.scripts]` entry point is correctly configured for `asa` binary.

### Key design decisions

- Tab-separated fields in compact output for easy parsing with `cut`/`awk`.
- Status field for tasks shows completion marker (e.g., checkmark or "done"/"open") rather than raw API status object.
- Text previews truncated to 80 chars with ellipsis.
- `--json` outputs the raw API response dict, not a reformatted version. This preserves all fields for agent consumption.
- The `output()` function is the single point of control for all command output, making it easy to add new formats later.

## Acceptance Tests

- `test_format_task_compact` -- Verify one-line format with GID, status, name.
- `test_format_task_json` -- Verify full JSON output.
- `test_output_list_compact` -- Multiple items, one line each.
- `test_output_list_json` -- Multiple items as JSON array.
- `test_text_truncation` -- Long text truncated at 80 chars with ellipsis.
- `test_uv_tool_install` -- Run `uv tool install .` and verify `asa --help` works.
- `test_json_flag_all_commands` -- Parametrized test checking `--json` is accepted by every command.

## Dependencies

- SPEC-001 through SPEC-005 (all commands must exist before retrofitting)

## Lifecycle

| Phase | Date | Commit | Notes |
|-------|------|--------|-------|
| Proposed | 2026-03-22 | -- | Initial creation |
| Complete | 2026-03-22 | -- | Transitioned to Complete |
