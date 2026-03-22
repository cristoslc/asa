"""Name-to-GID cache and resolution for projects and sections."""

import json
import sys
from pathlib import Path

import click
import requests

from asa.client import get_token

API_BASE = "https://app.asana.com/api/1.0"

CACHE_PATH = Path.home() / ".asa-cache.json"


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


class CacheStore:
    """Read/write ~/.asa-cache.json."""

    def __init__(self, path: Path | None = None):
        self.path = path or CACHE_PATH
        self._data = self._load()

    def _load(self) -> dict:
        if self.path.is_file():
            return json.loads(self.path.read_text())
        return {"projects": {}, "sections": {}}

    def save(self):
        self.path.write_text(json.dumps(self._data, indent=2) + "\n")

    def clear(self):
        if self.path.is_file():
            self.path.unlink()
        self._data = {"projects": {}, "sections": {}}

    @property
    def projects(self) -> dict:
        return self._data.setdefault("projects", {})

    @property
    def sections(self) -> dict:
        return self._data.setdefault("sections", {})


def _is_gid(value: str) -> bool:
    """Check if a string looks like an Asana GID (all digits)."""
    return value.isdigit()


def resolve_project(name_or_gid: str, cache: CacheStore | None = None) -> str:
    """Resolve a project name or GID to a GID.

    If the input is all digits, return as-is.
    Otherwise, try cache lookup, then API lookup.
    """
    if _is_gid(name_or_gid):
        return name_or_gid

    if cache is None:
        cache = CacheStore()

    # Case-insensitive substring match in cache
    query = name_or_gid.lower()
    matches = [
        (name, gid)
        for name, gid in cache.projects.items()
        if query in name.lower()
    ]

    if len(matches) == 1:
        return matches[0][1]
    if len(matches) > 1:
        candidates = "\n".join(f"  {name} ({gid})" for name, gid in matches)
        click.echo(f"Ambiguous project name '{name_or_gid}'. Matches:\n{candidates}", err=True)
        sys.exit(1)

    # Cache miss — fetch from API
    ws_gid = _get_default_workspace()
    resp = requests.get(
        f"{API_BASE}/projects",
        headers=_headers(),
        params={"workspace": ws_gid, "opt_fields": "gid,name"},
        timeout=15,
    )
    resp.raise_for_status()

    for p in resp.json()["data"]:
        cache.projects[p["name"]] = p["gid"]
    cache.save()

    # Retry match
    matches = [
        (name, gid)
        for name, gid in cache.projects.items()
        if query in name.lower()
    ]

    if len(matches) == 1:
        return matches[0][1]
    if len(matches) > 1:
        candidates = "\n".join(f"  {name} ({gid})" for name, gid in matches)
        click.echo(f"Ambiguous project name '{name_or_gid}'. Matches:\n{candidates}", err=True)
        sys.exit(1)

    click.echo(f"Project not found: '{name_or_gid}'", err=True)
    sys.exit(1)


def resolve_section(name_or_gid: str, project_gid: str, cache: CacheStore | None = None) -> str:
    """Resolve a section name or GID to a GID within a project."""
    if _is_gid(name_or_gid):
        return name_or_gid

    if cache is None:
        cache = CacheStore()

    query = name_or_gid.lower()
    prefix = f"{project_gid}:"

    # Check cache
    matches = [
        (key.split(":", 1)[1], gid)
        for key, gid in cache.sections.items()
        if key.startswith(prefix) and query in key.split(":", 1)[1].lower()
    ]

    if len(matches) == 1:
        return matches[0][1]
    if len(matches) > 1:
        candidates = "\n".join(f"  {name} ({gid})" for name, gid in matches)
        click.echo(f"Ambiguous section name '{name_or_gid}'. Matches:\n{candidates}", err=True)
        sys.exit(1)

    # Cache miss — fetch sections for this project
    resp = requests.get(
        f"{API_BASE}/projects/{project_gid}/sections",
        headers=_headers(),
        params={"opt_fields": "gid,name"},
        timeout=15,
    )
    resp.raise_for_status()

    for s in resp.json()["data"]:
        cache.sections[f"{project_gid}:{s['name']}"] = s["gid"]
    cache.save()

    # Retry
    matches = [
        (key.split(":", 1)[1], gid)
        for key, gid in cache.sections.items()
        if key.startswith(prefix) and query in key.split(":", 1)[1].lower()
    ]

    if len(matches) == 1:
        return matches[0][1]
    if len(matches) > 1:
        candidates = "\n".join(f"  {name} ({gid})" for name, gid in matches)
        click.echo(f"Ambiguous section name '{name_or_gid}'. Matches:\n{candidates}", err=True)
        sys.exit(1)

    click.echo(f"Section not found: '{name_or_gid}'", err=True)
    sys.exit(1)


@click.group()
def cache():
    """Manage the name lookup cache."""


@cache.command("clear")
def cache_clear():
    """Clear the name lookup cache."""
    store = CacheStore()
    store.clear()
    click.echo("Cache cleared.")
