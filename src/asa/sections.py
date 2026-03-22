"""Section listing and task move commands."""

import json as json_lib
import sys

import click
import requests

from asa.client import get_token, TokenNotFoundError
from asa.cache import resolve_project

API_BASE = "https://app.asana.com/api/1.0"


def _headers() -> dict:
    return {"Authorization": f"Bearer {get_token()}"}


@click.command("sections")
@click.argument("project")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON.")
def sections(project: str, as_json: bool):
    """List sections in a PROJECT (name or GID)."""
    try:
        project_gid = resolve_project(project)
        resp = requests.get(
            f"{API_BASE}/projects/{project_gid}/sections",
            headers=_headers(),
            params={"opt_fields": "gid,name"},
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
            click.echo("No sections found.")
        for s in data:
            click.echo(f"{s['gid']}  {s['name']}")
