"""Shared output formatting for all asa commands."""

import json as json_lib
from typing import Any, Callable

import click


def truncate(text: str, max_len: int = 80) -> str:
    """Truncate text with ellipsis if longer than max_len."""
    if len(text) <= max_len:
        return text
    return text[: max_len - 1] + "…"


def format_task(t: dict) -> str:
    """Format a task as a compact one-liner."""
    status = "done" if t.get("completed") else "open"
    due = t.get("due_on") or ""
    name = t.get("name", "")
    gid = t.get("gid", "")
    parts = [gid, status]
    if due:
        parts.append(due)
    parts.append(name)
    return "\t".join(parts)


def format_project(p: dict) -> str:
    """Format a project as a compact one-liner."""
    return f"{p.get('gid', '')}\t{p.get('name', '')}"


def format_section(s: dict) -> str:
    """Format a section as a compact one-liner."""
    return f"{s.get('gid', '')}\t{s.get('name', '')}"


def format_comment(c: dict) -> str:
    """Format a comment/story as a compact one-liner."""
    author = c.get("created_by", {}).get("name", "Unknown")
    text_preview = truncate(c.get("text") or "", 80)
    created = (c.get("created_at") or "")[:10]
    return f"{c.get('gid', '')}\t{created}\t{author}\t{text_preview}"


def format_attachment(a: dict) -> str:
    """Format an attachment as a compact one-liner."""
    url_str = a.get("download_url") or a.get("resource_subtype", "")
    return f"{a.get('gid', '')}\t{a.get('name', '')}\t{url_str}"


def output(data: Any, as_json: bool, formatter: Callable | None = None) -> None:
    """Output a single item — JSON or formatted."""
    if as_json:
        click.echo(json_lib.dumps(data, indent=2))
    elif formatter:
        click.echo(formatter(data))
    else:
        click.echo(json_lib.dumps(data, indent=2))


def output_list(items: list, formatter: Callable, as_json: bool,
                empty_msg: str = "No items found.") -> None:
    """Output a list of items — JSON array or one formatted line each."""
    if as_json:
        click.echo(json_lib.dumps(items, indent=2))
    else:
        if not items:
            click.echo(empty_msg)
        for item in items:
            click.echo(formatter(item))
