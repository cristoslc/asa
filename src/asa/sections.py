"""Section listing command."""

import sys

import click

from asa.client import get_sections_api, TokenNotFoundError
from asa.cache import resolve_project
from asa.formatting import format_section, output_list


@click.command("sections")
@click.argument("project")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON.")
def sections(project: str, as_json: bool):
    """List sections in a PROJECT (name or GID)."""
    try:
        project_gid = resolve_project(project)
        api = get_sections_api()
        data = list(api.get_sections_for_project(project_gid, {
            "opt_fields": "gid,name",
        }))
    except TokenNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    output_list(data, format_section, as_json, empty_msg="No sections found.")
