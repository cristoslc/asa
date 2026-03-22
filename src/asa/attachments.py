"""Attachment commands: upload files, attach URLs, list attachments."""

import json as json_lib
import mimetypes
import sys
from pathlib import Path

import click
import requests

from asa.client import get_token, TokenNotFoundError

API_BASE = "https://app.asana.com/api/1.0"


def _headers() -> dict:
    return {"Authorization": f"Bearer {get_token()}"}


@click.group()
def attach():
    """Manage task attachments."""


@attach.command("add")
@click.argument("task_gid")
@click.option("--file", "file_path", default=None, type=click.Path(), help="Local file to upload.")
@click.option("--url", default=None, help="URL to attach.")
@click.option("--name", "attach_name", default=None, help="Attachment name (required with --url).")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON.")
def attach_add(task_gid: str, file_path: str | None, url: str | None,
               attach_name: str | None, as_json: bool):
    """Attach a file or URL to a task."""
    if file_path and url:
        click.echo("Error: --file and --url are mutually exclusive.", err=True)
        sys.exit(1)
    if not file_path and not url:
        click.echo("Error: provide either --file or --url.", err=True)
        sys.exit(1)

    try:
        if file_path:
            data = _upload_file(task_gid, file_path)
        else:
            if not attach_name:
                attach_name = url
            data = _attach_url(task_gid, url, attach_name)
    except TokenNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except FileNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    if as_json:
        click.echo(json_lib.dumps(data, indent=2))
    else:
        click.echo(f"Attached: {data.get('gid', '')}  {data.get('name', '')}")


def _upload_file(task_gid: str, file_path: str) -> dict:
    """Upload a local file using raw requests (bypasses SDK's broken multipart)."""
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")

    mime_type = mimetypes.guess_type(str(path))[0] or "application/octet-stream"

    with open(path, "rb") as f:
        resp = requests.post(
            f"{API_BASE}/attachments",
            headers={"Authorization": f"Bearer {get_token()}"},
            data={"parent": task_gid},
            files={"file": (path.name, f, mime_type)},
            timeout=60,
        )

    resp.raise_for_status()
    return resp.json()["data"]


def _attach_url(task_gid: str, url: str, name: str) -> dict:
    """Attach a URL to a task."""
    resp = requests.post(
        f"{API_BASE}/attachments",
        headers={**_headers(), "Content-Type": "application/json"},
        json={
            "data": {
                "parent": task_gid,
                "resource_subtype": "external",
                "url": url,
                "name": name,
            }
        },
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()["data"]


@attach.command("list")
@click.argument("task_gid")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON.")
def attach_list(task_gid: str, as_json: bool):
    """List attachments on a task."""
    try:
        resp = requests.get(
            f"{API_BASE}/tasks/{task_gid}/attachments",
            headers=_headers(),
            params={"opt_fields": "gid,name,download_url,resource_subtype"},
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
            click.echo("No attachments found.")
        for a in data:
            url_str = a.get("download_url") or a.get("resource_subtype", "")
            click.echo(f"{a['gid']}  {a.get('name', '')}  {url_str}")
