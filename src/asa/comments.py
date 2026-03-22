"""Comment commands: add and list stories on tasks."""

import json as json_lib
import sys

import click
import requests

from asa.client import get_token, TokenNotFoundError

API_BASE = "https://app.asana.com/api/1.0"


def _headers() -> dict:
    return {"Authorization": f"Bearer {get_token()}"}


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
        resp = requests.post(
            f"{API_BASE}/tasks/{task_gid}/stories",
            headers={**_headers(), "Content-Type": "application/json"},
            json={"data": {"text": text}},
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
        click.echo(f"Comment added: {data.get('gid', '')}")


@comment.command("list")
@click.argument("task_gid")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON.")
def comment_list(task_gid: str, as_json: bool):
    """List comments on a task."""
    try:
        resp = requests.get(
            f"{API_BASE}/tasks/{task_gid}/stories",
            headers=_headers(),
            params={"opt_fields": "gid,created_at,created_by.name,text,type"},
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
    # Filter to only comment-type stories
    comments = [s for s in data if s.get("type") == "comment"]

    if as_json:
        click.echo(json_lib.dumps(comments, indent=2))
    else:
        if not comments:
            click.echo("No comments found.")
        for c in comments:
            author = c.get("created_by", {}).get("name", "Unknown")
            text_preview = (c.get("text") or "")[:80]
            created = c.get("created_at", "")[:10]
            click.echo(f"{c['gid']}  {created}  {author}  {text_preview}")
