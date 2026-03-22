"""Tests for asa auth commands."""

import json
import os
import stat
from pathlib import Path
from unittest.mock import patch, MagicMock

from click.testing import CliRunner

from asa.cli import cli


class TestAuthLogin:
    """asa auth login — saves PAT to ~/.asa-token."""

    def test_saves_token(self, tmp_path):
        """Login saves token with correct permissions."""
        token_path = tmp_path / ".asa-token"
        runner = CliRunner()

        with patch("asa.auth.get_token_path", return_value=token_path):
            result = runner.invoke(cli, ["auth", "login"], input="my-secret-pat\n")

        assert result.exit_code == 0
        assert token_path.read_text().strip() == "my-secret-pat"
        # Check file permissions are 0600
        mode = oct(token_path.stat().st_mode & 0o777)
        assert mode == "0o600"

    def test_login_with_token_flag(self, tmp_path):
        """Login accepts --token flag for non-interactive use."""
        token_path = tmp_path / ".asa-token"
        runner = CliRunner()

        with patch("asa.auth.get_token_path", return_value=token_path):
            result = runner.invoke(cli, ["auth", "login", "--token", "flag-pat"])

        assert result.exit_code == 0
        assert token_path.read_text().strip() == "flag-pat"


class TestAuthStatus:
    """asa auth status — validates token against /users/me."""

    def test_status_success(self, tmp_path, monkeypatch):
        """Shows user info on valid token."""
        (tmp_path / ".asa-token").write_text("valid-pat\n")
        monkeypatch.chdir(tmp_path)

        mock_response = {
            "data": {
                "gid": "12345",
                "name": "Test User",
                "email": "test@example.com",
                "workspaces": [{"gid": "99999", "name": "My Workspace"}],
            }
        }

        runner = CliRunner()
        with patch("asa.client.Path.home", return_value=tmp_path / "nohome"):
            with patch("asa.auth.requests.get") as mock_get:
                mock_get.return_value = MagicMock(
                    status_code=200,
                    json=lambda: mock_response,
                )
                result = runner.invoke(cli, ["auth", "status"])

        assert result.exit_code == 0
        assert "Test User" in result.output
        assert "test@example.com" in result.output

    def test_status_invalid_token(self, tmp_path, monkeypatch):
        """Shows error on invalid token."""
        (tmp_path / ".asa-token").write_text("bad-pat\n")
        monkeypatch.chdir(tmp_path)

        runner = CliRunner()
        with patch("asa.client.Path.home", return_value=tmp_path / "nohome"):
            with patch("asa.auth.requests.get") as mock_get:
                mock_get.return_value = MagicMock(
                    status_code=401,
                    json=lambda: {"errors": [{"message": "Not Authorized"}]},
                )
                result = runner.invoke(cli, ["auth", "status"])

        assert result.exit_code != 0 or "error" in result.output.lower() or "not authorized" in result.output.lower()

    def test_status_no_token(self, tmp_path, monkeypatch):
        """Shows error when no token file exists."""
        empty = tmp_path / "empty"
        empty.mkdir()
        monkeypatch.chdir(empty)

        runner = CliRunner()
        with patch("asa.client.Path.home", return_value=tmp_path / "nohome"):
            result = runner.invoke(cli, ["auth", "status"])

        assert result.exit_code != 0 or "no .asa-token" in result.output.lower() or "error" in result.output.lower()
