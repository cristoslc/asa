"""Task CRUD commands."""

import json as json_lib
import sys

import click
import requests

from asa.client import get_token, TokenNotFoundError
from asa.cache import resolve_project, resolve_section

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


@click.group()
def task():
    """Manage Asana tasks."""


@task.command("list")
@click.argument("project")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON.")
def task_list(project: str, as_json: bool):
    """List tasks in a PROJECT (name or GID)."""
    try:
        project_gid = resolve_project(project)
        resp = requests.get(
            f"{API_BASE}/tasks",
            headers=_headers(),
            params={
                "project": project_gid,
                "opt_fields": "gid,name,completed,due_on,assignee.name",
            },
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


@task.command("get")
@click.argument("task_gid")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON.")
def task_get(task_gid: str, as_json: bool):
    """Show details of a single task."""
    try:
        resp = requests.get(
            f"{API_BASE}/tasks/{task_gid}",
            headers=_headers(),
            params={
                "opt_fields": "gid,name,completed,due_on,notes,assignee.name,projects.name,memberships.section.name",
            },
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
        status = "done" if data.get("completed") else "open"
        click.echo(f"{data['gid']}  {status}  {data.get('name', '')}")
        if data.get("due_on"):
            click.echo(f"  Due: {data['due_on']}")
        if data.get("assignee"):
            click.echo(f"  Assignee: {data['assignee'].get('name', 'Unknown')}")
        if data.get("notes"):
            click.echo(f"  Notes: {data['notes'][:200]}")
        projects = data.get("projects", [])
        if projects:
            click.echo(f"  Projects: {', '.join(p['name'] for p in projects)}")


@task.command("create")
@click.option("--name", required=True, help="Task name.")
@click.option("--project", "project_gid", required=True, help="Project (name or GID).")
@click.option("--section", "section_gid", default=None, help="Section (name or GID).")
@click.option("--assignee", default=None, help="Assignee (GID or 'me').")
@click.option("--due", "due_on", default=None, help="Due date (YYYY-MM-DD).")
@click.option("--notes", default=None, help="Task description.")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON.")
def task_create(name: str, project_gid: str, section_gid: str | None,
                assignee: str | None, due_on: str | None,
                notes: str | None, as_json: bool):
    """Create a new task."""
    project_gid = resolve_project(project_gid)
    if section_gid:
        section_gid = resolve_section(section_gid, project_gid)
    body: dict = {
        "name": name,
        "projects": [project_gid],
    }
    if assignee:
        body["assignee"] = assignee
    if due_on:
        body["due_on"] = due_on
    if notes:
        body["notes"] = notes

    try:
        resp = requests.post(
            f"{API_BASE}/tasks",
            headers={**_headers(), "Content-Type": "application/json"},
            json={"data": body},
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

    # If section specified, add task to section
    if section_gid:
        try:
            sec_resp = requests.post(
                f"{API_BASE}/sections/{section_gid}/addTask",
                headers={**_headers(), "Content-Type": "application/json"},
                json={"data": {"task": data["gid"]}},
                timeout=15,
            )
            sec_resp.raise_for_status()
        except requests.HTTPError:
            click.echo(f"Warning: task created but failed to add to section: {sec_resp.text}", err=True)

    if as_json:
        click.echo(json_lib.dumps(data, indent=2))
    else:
        click.echo(f"Created: {data['gid']}  {data.get('name', '')}")


@task.command("update")
@click.argument("task_gid")
@click.option("--name", default=None, help="New task name.")
@click.option("--assignee", default=None, help="New assignee (GID or 'me').")
@click.option("--due", "due_on", default=None, help="New due date (YYYY-MM-DD).")
@click.option("--notes", default=None, help="New task description.")
@click.option("--completed/--no-completed", default=None, help="Mark as completed/incomplete.")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON.")
def task_update(task_gid: str, name: str | None, assignee: str | None,
                due_on: str | None, notes: str | None,
                completed: bool | None, as_json: bool):
    """Update a task's fields."""
    body: dict = {}
    if name is not None:
        body["name"] = name
    if assignee is not None:
        body["assignee"] = assignee
    if due_on is not None:
        body["due_on"] = due_on
    if notes is not None:
        body["notes"] = notes
    if completed is not None:
        body["completed"] = completed

    if not body:
        click.echo("Error: no fields to update. Use --name, --assignee, --due, --notes, or --completed.", err=True)
        sys.exit(1)

    try:
        resp = requests.put(
            f"{API_BASE}/tasks/{task_gid}",
            headers={**_headers(), "Content-Type": "application/json"},
            json={"data": body},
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
        click.echo(f"Updated: {data['gid']}  {data.get('name', '')}")


@task.command("move")
@click.argument("task_gid")
@click.option("--section", "section_gid", required=True, help="Target section GID.")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON.")
def task_move(task_gid: str, section_gid: str, as_json: bool):
    """Move a task to a section."""
    try:
        resp = requests.post(
            f"{API_BASE}/sections/{section_gid}/addTask",
            headers={**_headers(), "Content-Type": "application/json"},
            json={"data": {"task": task_gid}},
            timeout=15,
        )
        resp.raise_for_status()
    except TokenNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except requests.HTTPError:
        click.echo(f"Error: {resp.status_code} {resp.text}", err=True)
        sys.exit(1)

    if as_json:
        click.echo(json_lib.dumps(resp.json(), indent=2))
    else:
        click.echo(f"Moved task {task_gid} to section {section_gid}")


@task.command("delete")
@click.argument("task_gid")
@click.option("-f", "--force", is_flag=True, help="Skip confirmation.")
def task_delete(task_gid: str, force: bool):
    """Delete a task."""
    if not force:
        click.confirm(f"Delete task {task_gid}?", abort=True)

    try:
        resp = requests.delete(
            f"{API_BASE}/tasks/{task_gid}",
            headers=_headers(),
            timeout=15,
        )
        resp.raise_for_status()
    except TokenNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except requests.HTTPError:
        click.echo(f"Error: {resp.status_code} {resp.text}", err=True)
        sys.exit(1)

    click.echo(f"Deleted: {task_gid}")
