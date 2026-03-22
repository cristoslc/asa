"""Asana SDK client wrapper with token resolution."""

from pathlib import Path

import asana


class TokenNotFoundError(Exception):
    """Raised when no .asa-token file can be found."""


def get_token() -> str:
    """Resolve PAT token from .asa-token files.

    Resolution order:
    1. .asa-token in current working directory
    2. ~/.asa-token in home directory
    """
    cwd_token = Path.cwd() / ".asa-token"
    if cwd_token.is_file():
        return cwd_token.read_text().strip()

    home_token = Path.home() / ".asa-token"
    if home_token.is_file():
        return home_token.read_text().strip()

    raise TokenNotFoundError(
        "No .asa-token file found. Run `asa auth login` to set up authentication."
    )


def get_client() -> asana.ApiClient:
    """Return a configured Asana API client using the resolved token."""
    token = get_token()
    configuration = asana.Configuration()
    configuration.access_token = token
    return asana.ApiClient(configuration)


def get_tasks_api() -> asana.TasksApi:
    """Return a TasksApi instance with the resolved token."""
    return asana.TasksApi(get_client())


def get_projects_api() -> asana.ProjectsApi:
    """Return a ProjectsApi instance with the resolved token."""
    return asana.ProjectsApi(get_client())


def get_sections_api() -> asana.SectionsApi:
    """Return a SectionsApi instance with the resolved token."""
    return asana.SectionsApi(get_client())


def get_stories_api() -> asana.StoriesApi:
    """Return a StoriesApi instance with the resolved token."""
    return asana.StoriesApi(get_client())


def get_users_api() -> asana.UsersApi:
    """Return a UsersApi instance with the resolved token."""
    return asana.UsersApi(get_client())
