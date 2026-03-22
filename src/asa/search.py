"""Search command for finding tasks across the workspace."""

import json as json_lib
import sys

import click
import requests

from asa.client import get_token, TokenNotFoundError
from asa.cache import resolve_project, _get_default_workspace

API_BASE = "https://app.asana.com/api/1.0"


def _headers() -> dict:
    return {"Authorization": f"Bearer {get_token()}"}


def _fmt_task(t: dict) -> str:
    """Format a task as a compact one-liner."""
    status = "done" if t.get("completed") else "open"
    due = t.get("due_on") or ""
    name = t.get("name", "")
    gid = t.get("gid", "")
    parts = [gid, status, due, name] if due else [gid, status, name]
    return "  ".join(parts)


@click.command("search")
@click.argument("query")
@click.option("--project", default=None, help="Filter by project (name or GID).")
@click.option("--assignee", default=None, help="Filter by assignee (GID or 'me').")
@click.option("--completed/--no-completed", default=None, help="Filter by completion status.")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON.")
def search(query: str, project: str | None, assignee: str | None,
           completed: bool | None, as_json: bool):
    """Search tasks in the workspace."""
    try:
        ws_gid = _get_default_workspace()

        params = {
            "text": query,
            "opt_fields": "gid,name,completed,due_on",
        }

        if project:
            params["projects.any"] = resolve_project(project)
        if assignee:
            params["assignee.any"] = assignee
        if completed is True:
            params["completed"] = "true"
        elif completed is False:
            params["completed"] = "false"

        resp = requests.get(
            f"{API_BASE}/workspaces/{ws_gid}/tasks/search",
            headers=_headers(),
            params=params,
            timeout=15,
        )
        resp.raise_for_status()
    except TokenNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except requests.HTTPError:
        click.echo(f"Error: {resp.status_code} {resp.text}", err=True)
        sys.exit(1)

    data = resp.json()["data"]
    if as_json:
        click.echo(json_lib.dumps(data, indent=2))
    else:
        if not data:
            click.echo("No tasks found.")
        for t in data:
            click.echo(_fmt_task(t))
