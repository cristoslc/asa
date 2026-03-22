"""Comment commands: add and list stories on tasks."""

import sys

import click

from asa.client import get_stories_api, TokenNotFoundError
from asa.formatting import format_comment, output, output_list


@click.group()
def comment():
    """Manage task comments."""


@comment.command("add")
@click.argument("task_gid")
@click.option("--text", required=True, help="Comment text.")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON.")
def comment_add(task_gid: str, text: str, as_json: bool):
    """Add a comment to a task."""
    try:
        api = get_stories_api()
        data = api.create_story_for_task({"data": {"text": text}}, task_gid, {})
    except TokenNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    if as_json:
        output(data, as_json=True)
    else:
        click.echo(f"Comment added: {data.get('gid', '')}")


@comment.command("list")
@click.argument("task_gid")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON.")
def comment_list(task_gid: str, as_json: bool):
    """List comments on a task."""
    try:
        api = get_stories_api()
        data = list(api.get_stories_for_task(task_gid, {
            "opt_fields": "gid,created_at,created_by.name,text,type",
        }))
    except TokenNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    # Filter to only comment-type stories
    comments = [s for s in data if s.get("type") == "comment"]
    output_list(comments, format_comment, as_json, empty_msg="No comments found.")
