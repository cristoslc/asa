"""Project listing commands."""

import sys

import click

from asa.client import get_projects_api, get_users_api, TokenNotFoundError
from asa.formatting import format_project, output_list


def _get_default_workspace() -> str:
    """Get the first workspace GID from /users/me."""
    api = get_users_api()
    me = api.get_user("me", {"opt_fields": "workspaces.gid"})
    workspaces = me.get("workspaces", [])
    if not workspaces:
        click.echo("Error: no workspaces found.", err=True)
        sys.exit(1)
    return workspaces[0]["gid"]


@click.command("projects")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON.")
def projects(as_json: bool):
    """List all projects in the default workspace."""
    try:
        ws_gid = _get_default_workspace()
        api = get_projects_api()
        data = list(api.get_projects({
            "workspace": ws_gid,
            "opt_fields": "gid,name,archived",
        }))
    except TokenNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    # Filter out archived projects by default
    data = [p for p in data if not p.get("archived")]
    output_list(data, format_project, as_json, empty_msg="No projects found.")
