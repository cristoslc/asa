"""Name-to-GID cache and resolution for projects and sections."""

import json
import sys
from pathlib import Path

import click

from asa.client import get_users_api, get_projects_api, get_sections_api

CACHE_PATH = Path.home() / ".asa-cache.json"


def _get_default_workspace() -> str:
    """Get the first workspace GID from /users/me."""
    api = get_users_api()
    me = api.get_user("me", {"opt_fields": "workspaces.gid"})
    workspaces = me.get("workspaces", [])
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
    """Resolve a project name or GID to a GID."""
    if _is_gid(name_or_gid):
        return name_or_gid

    if cache is None:
        cache = CacheStore()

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

    # Cache miss — fetch from API via SDK
    ws_gid = _get_default_workspace()
    api = get_projects_api()
    projects = list(api.get_projects({
        "workspace": ws_gid,
        "opt_fields": "gid,name",
    }))

    for p in projects:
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

    # Cache miss — fetch sections via SDK
    api = get_sections_api()
    sections = list(api.get_sections_for_project(project_gid, {
        "opt_fields": "gid,name",
    }))

    for s in sections:
        cache.sections[f"{project_gid}:{s['name']}"] = s["gid"]
    cache.save()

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
