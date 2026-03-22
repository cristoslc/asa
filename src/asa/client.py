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
