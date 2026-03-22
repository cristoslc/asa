"""Project listing commands."""

import json as json_lib
import sys

import click
import requests

from asa.client import get_token, TokenNotFoundError

API_BASE = "https://app.asana.com/api/1.0"


def _headers() -> dict:
    return {"Authorization": f"Bearer {get_token()}"}


def _get_default_workspace() -> str:
    """Get the first workspace GID from /users/me."""
    resp = requests.get(
        f"{API_BASE}/users/me",
        headers=_headers(),
        params={"opt_fields": "workspaces.gid"},
        timeout=10,
    )
    resp.raise_for_status()
    workspaces = resp.json()["data"].get("workspaces", [])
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
        resp = requests.get(
            f"{API_BASE}/projects",
            headers=_headers(),
            params={
                "workspace": ws_gid,
                "opt_fields": "gid,name,archived",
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
    # Filter out archived projects by default
    data = [p for p in data if not p.get("archived")]

    if as_json:
        click.echo(json_lib.dumps(data, indent=2))
    else:
        if not data:
            click.echo("No projects found.")
        for p in data:
            click.echo(f"{p['gid']}  {p['name']}")
