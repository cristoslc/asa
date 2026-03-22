"""Auth commands: login and status."""

import os
import sys
from pathlib import Path

import click
import requests

from asa.client import get_token, TokenNotFoundError


def get_token_path() -> Path:
    """Return the default token storage path (~/.asa-token)."""
    return Path.home() / ".asa-token"


@click.group()
def auth():
    """Manage Asana authentication."""


@auth.command()
@click.option("--token", default=None, help="PAT token (non-interactive).")
def login(token: str | None):
    """Save an Asana Personal Access Token."""
    if token is None:
        token = click.prompt("Enter your Asana PAT", hide_input=True)

    token_path = get_token_path()
    token_path.write_text(token.strip() + "\n")
    os.chmod(token_path, 0o600)
    click.echo(f"Token saved to {token_path}")


@auth.command()
def status():
    """Check authentication status."""
    try:
        pat = get_token()
    except TokenNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    resp = requests.get(
        "https://app.asana.com/api/1.0/users/me",
        headers={"Authorization": f"Bearer {pat}"},
        timeout=10,
    )

    if resp.status_code != 200:
        try:
            msg = resp.json().get("errors", [{}])[0].get("message", "Unknown error")
        except Exception:
            msg = f"HTTP {resp.status_code}"
        click.echo(f"Error: {msg}", err=True)
        sys.exit(1)

    data = resp.json()["data"]
    click.echo(f"Authenticated as: {data['name']} ({data['email']})")
    workspaces = data.get("workspaces", [])
    if workspaces:
        ws_names = ", ".join(w["name"] for w in workspaces)
        click.echo(f"Workspaces: {ws_names}")
