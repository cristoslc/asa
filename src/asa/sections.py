"""Section listing and task move commands."""

import sys

import click
import requests

from asa.client import get_token, TokenNotFoundError
from asa.cache import resolve_project
from asa.formatting import format_section, output_list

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
    output_list(data, format_section, as_json, empty_msg="No sections found.")
