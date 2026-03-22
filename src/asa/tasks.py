"""Task CRUD commands."""

import sys

import click

from asa.client import get_tasks_api, get_sections_api, TokenNotFoundError
from asa.cache import resolve_project, resolve_section
from asa.formatting import format_task, output, output_list


@click.group()
def task():
    """Manage Asana tasks."""


@task.command("list")
@click.argument("project")
@click.option("--by-section", is_flag=True, help="Group tasks by section.")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON.")
def task_list(project: str, by_section: bool, as_json: bool):
    """List tasks in a PROJECT (name or GID)."""
    try:
        project_gid = resolve_project(project)
        if by_section:
            _list_by_section(project_gid, as_json)
        else:
            api = get_tasks_api()
            data = list(api.get_tasks({
                "project": project_gid,
                "opt_fields": "gid,name,completed,due_on,assignee.name",
            }))
            output_list(data, format_task, as_json, empty_msg="No tasks found.")
    except TokenNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


def _list_by_section(project_gid: str, as_json: bool):
    """List tasks grouped by section."""
    import json as json_lib
    sections_api = get_sections_api()
    tasks_api = get_tasks_api()

    sections = list(sections_api.get_sections_for_project(project_gid, {
        "opt_fields": "gid,name",
    }))

    if as_json:
        result = []
        for sec in sections:
            tasks = list(tasks_api.get_tasks({
                "section": sec["gid"],
                "opt_fields": "gid,name,completed,due_on,assignee.name",
            }))
            result.append({"section": sec, "tasks": tasks})
        click.echo(json_lib.dumps(result, indent=2))
    else:
        for sec in sections:
            tasks = list(tasks_api.get_tasks({
                "section": sec["gid"],
                "opt_fields": "gid,name,completed,due_on,assignee.name",
            }))
            click.echo(f"\n## {sec['name']}")
            if not tasks:
                click.echo("  (empty)")
            for t in tasks:
                click.echo(f"  {format_task(t)}")


@task.command("get")
@click.argument("task_gid")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON.")
def task_get(task_gid: str, as_json: bool):
    """Show details of a single task."""
    try:
        api = get_tasks_api()
        data = api.get_task(task_gid, {
            "opt_fields": "gid,name,completed,due_on,notes,assignee.name,projects.name,memberships.section.name",
        })
    except TokenNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    if as_json:
        output(data, as_json=True)
    else:
        click.echo(format_task(data))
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
        api = get_tasks_api()
        data = api.create_task({"data": body}, {})
    except TokenNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    # If section specified, add task to section
    if section_gid:
        try:
            sections_api = get_sections_api()
            sections_api.add_task_for_section(section_gid, {"data": {"task": data["gid"]}})
        except Exception as e:
            click.echo(f"Warning: task created but failed to add to section: {e}", err=True)

    if as_json:
        output(data, as_json=True)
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
        api = get_tasks_api()
        data = api.update_task({"data": body}, task_gid, {})
    except TokenNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    if as_json:
        output(data, as_json=True)
    else:
        click.echo(f"Updated: {data['gid']}  {data.get('name', '')}")


@task.command("move")
@click.argument("task_gid")
@click.option("--section", "section_gid", required=True, help="Target section GID.")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON.")
def task_move(task_gid: str, section_gid: str, as_json: bool):
    """Move a task to a section."""
    try:
        api = get_sections_api()
        result = api.add_task_for_section(section_gid, {"body": {"data": {"task": task_gid}}})
    except TokenNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    if as_json:
        output(result or {}, as_json=True)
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
        api = get_tasks_api()
        api.delete_task(task_gid)
    except TokenNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    click.echo(f"Deleted: {task_gid}")
