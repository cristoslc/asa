"""Tests for asa.client — token resolution and client creation."""

import os
from pathlib import Path
from unittest.mock import patch

import pytest

from asa.client import (
    get_client, get_token, TokenNotFoundError,
    get_tasks_api, get_projects_api, get_sections_api,
    get_stories_api, get_users_api,
)
import asana


class TestGetToken:
    """Token resolution: cwd first, then home."""

    def test_reads_cwd_token_first(self, tmp_path, monkeypatch):
        """When both .asa-token files exist, cwd wins."""
        cwd_token = tmp_path / "cwd"
        home_token = tmp_path / "home"
        cwd_token.mkdir()
        home_token.mkdir()

        (cwd_token / ".asa-token").write_text("cwd-pat\n")
        (home_token / ".asa-token").write_text("home-pat\n")

        monkeypatch.chdir(cwd_token)
        with patch("asa.client.Path.home", return_value=home_token):
            assert get_token() == "cwd-pat"

    def test_falls_back_to_home(self, tmp_path, monkeypatch):
        """When only ~/.asa-token exists, it is used."""
        cwd = tmp_path / "cwd"
        home = tmp_path / "home"
        cwd.mkdir()
        home.mkdir()

        (home / ".asa-token").write_text("home-pat\n")

        monkeypatch.chdir(cwd)
        with patch("asa.client.Path.home", return_value=home):
            assert get_token() == "home-pat"

    def test_raises_on_missing_token(self, tmp_path, monkeypatch):
        """Clear error when no token file found."""
        cwd = tmp_path / "empty"
        cwd.mkdir()
        monkeypatch.chdir(cwd)
        with patch("asa.client.Path.home", return_value=tmp_path / "nohome"):
            with pytest.raises(TokenNotFoundError, match="No .asa-token file found"):
                get_token()

    def test_strips_whitespace(self, tmp_path, monkeypatch):
        """Token is stripped of whitespace/newlines."""
        cwd = tmp_path / "cwd"
        cwd.mkdir()
        (cwd / ".asa-token").write_text("  my-token  \n")
        monkeypatch.chdir(cwd)
        with patch("asa.client.Path.home", return_value=tmp_path / "nohome"):
            assert get_token() == "my-token"


class TestGetClient:
    """Client creation from token."""

    def test_returns_configured_client(self, tmp_path, monkeypatch):
        """get_client() returns an asana client with the token set."""
        cwd = tmp_path / "cwd"
        cwd.mkdir()
        (cwd / ".asa-token").write_text("test-pat\n")
        monkeypatch.chdir(cwd)
        with patch("asa.client.Path.home", return_value=tmp_path / "nohome"):
            client = get_client()
            # The client should be an asana ApiClient
            assert client is not None


class TestSDKHelpers:
    """SDK API helper functions."""

    def _setup_token(self, tmp_path, monkeypatch):
        cwd = tmp_path / "cwd"
        cwd.mkdir(exist_ok=True)
        (cwd / ".asa-token").write_text("test-pat\n")
        monkeypatch.chdir(cwd)

    def test_get_tasks_api(self, tmp_path, monkeypatch):
        self._setup_token(tmp_path, monkeypatch)
        with patch("asa.client.Path.home", return_value=tmp_path / "nohome"):
            api = get_tasks_api()
            assert isinstance(api, asana.TasksApi)

    def test_get_projects_api(self, tmp_path, monkeypatch):
        self._setup_token(tmp_path, monkeypatch)
        with patch("asa.client.Path.home", return_value=tmp_path / "nohome"):
            api = get_projects_api()
            assert isinstance(api, asana.ProjectsApi)

    def test_get_sections_api(self, tmp_path, monkeypatch):
        self._setup_token(tmp_path, monkeypatch)
        with patch("asa.client.Path.home", return_value=tmp_path / "nohome"):
            api = get_sections_api()
            assert isinstance(api, asana.SectionsApi)

    def test_get_stories_api(self, tmp_path, monkeypatch):
        self._setup_token(tmp_path, monkeypatch)
        with patch("asa.client.Path.home", return_value=tmp_path / "nohome"):
            api = get_stories_api()
            assert isinstance(api, asana.StoriesApi)

    def test_get_users_api(self, tmp_path, monkeypatch):
        self._setup_token(tmp_path, monkeypatch)
        with patch("asa.client.Path.home", return_value=tmp_path / "nohome"):
            api = get_users_api()
            assert isinstance(api, asana.UsersApi)
