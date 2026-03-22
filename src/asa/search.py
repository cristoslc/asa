"""Search command for finding tasks across the workspace."""

import sys

import click

from asa.client import get_tasks_api, get_users_api, TokenNotFoundError
from asa.cache import resolve_project
from asa.formatting import format_task, output_list


def _get_default_workspace() -> str:
    """Get the first workspace GID from /users/me."""
    api = get_users_api()
    me = api.get_user("me", {"opt_fields": "workspaces.gid"})
    workspaces = me.get("workspaces", [])
    if not workspaces:
        click.echo("Error: no workspaces found.", err=True)
        sys.exit(1)
    return workspaces[0]["gid"]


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

        api = get_tasks_api()
        data = list(api.search_tasks_for_workspace(ws_gid, params))
    except TokenNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    output_list(data, format_task, as_json, empty_msg="No tasks found.")
