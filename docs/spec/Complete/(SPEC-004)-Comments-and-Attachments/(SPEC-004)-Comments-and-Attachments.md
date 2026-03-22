---
title: "Comments and Attachments"
artifact: SPEC-004
track: deliverable
status: Complete
author: cristos
created: 2026-03-22
last-updated: 2026-03-22
parent-epic: EPIC-001
depends-on-artifacts:
  - SPEC-001
success-criteria:
  - "`asa comment add TASK_GID --text TEXT` adds a comment to a task"
  - "`asa comment list TASK_GID` lists comments on a task"
  - "`asa attach TASK_GID --file PATH` uploads a local file reliably using raw requests"
  - "`asa attach TASK_GID --url URL --name NAME` creates a URL attachment via SDK"
  - "`asa attach list TASK_GID` lists attachments on a task"
  - "All commands support `--json` flag"
---

# Comments and Attachments

## Goal / Objective

Add comment and attachment management commands. The attachment upload is particularly important because the Asana Python SDK's built-in multipart upload is broken, so local file uploads must bypass the SDK and use `requests` directly.

## Implementation Details

### Files to create

- **`src/asa/comments.py`** -- Click commands:
  - `asa comment add TASK_GID --text TEXT` -- Add a plain-text comment (story) to a task.
  - `asa comment list TASK_GID` -- List comments/stories on a task. Compact output: `GID  created_at  author_name  text_preview`.

- **`src/asa/attachments.py`** -- Click commands:
  - `asa attach TASK_GID --file PATH` -- Upload a local file as an attachment. Uses `requests` library directly with multipart form-data POST to `https://app.asana.com/api/1.0/attachments` with bearer token auth. Does NOT use the SDK for this operation.
  - `asa attach TASK_GID --url URL --name NAME` -- Create a URL-type attachment via the SDK's `create_attachment_for_object` method.
  - `asa attach list TASK_GID` -- List attachments on a task. Compact output: `GID  name  download_url`.

### Key design decisions

- Local file upload bypasses SDK entirely. The SDK's multipart handling is known broken. Instead, use `requests.post()` with:
  - URL: `https://app.asana.com/api/1.0/attachments`
  - Headers: `Authorization: Bearer <PAT>`
  - Files: `{"file": (filename, file_handle, mime_type)}`
  - Data: `{"parent": task_gid}`
- MIME type auto-detected using Python's `mimetypes.guess_type()`.
- URL attachments use the SDK since that codepath works fine.
- `--file` and `--url` are mutually exclusive on `asa attach`.
- Comment text is plain text (not HTML/rich text) for simplicity.

### Files to modify

- **`src/asa/cli.py`** -- Register `comment` and `attach` command groups.

## Acceptance Tests

- `test_comment_add` -- Mocked API, verify story created with correct text.
- `test_comment_list` -- Mocked stories response, verify compact output.
- `test_attach_local_file` -- Mock `requests.post`, verify multipart form-data sent correctly with bearer auth.
- `test_attach_url` -- Mocked SDK call, verify URL attachment created.
- `test_attach_list` -- Mocked attachments response, verify compact output.
- `test_attach_file_not_found` -- Nonexistent file path, verify clear error message.
- `test_attach_mutual_exclusion` -- Both `--file` and `--url` provided, verify error.

## Dependencies

- SPEC-001 (client wrapper and token access for raw requests auth header)

## Lifecycle

| Phase | Date | Commit | Notes |
|-------|------|--------|-------|
| Proposed | 2026-03-22 | -- | Initial creation |
| Complete | 2026-03-22 | -- | Transitioned to Complete |
