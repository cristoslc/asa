"""Tests for comments and attachments commands."""

import json
from pathlib import Path
from unittest.mock import patch, MagicMock

from click.testing import CliRunner

from asa.cli import cli

MOCK_TOKEN = "test-pat"


def _mock_token(*args, **kwargs):
    return MOCK_TOKEN


def _mock_response(status_code=200, data=None):
    mock = MagicMock()
    mock.status_code = status_code
    mock.json.return_value = {"data": data if data is not None else []}
    mock.text = json.dumps({"data": data if data is not None else []})
    mock.raise_for_status = MagicMock()
    if status_code >= 400:
        mock.raise_for_status.side_effect = Exception(f"HTTP {status_code}")
    return mock


class TestCommentAdd:
    def test_add(self):
        runner = CliRunner()
        created = {"gid": "story1", "text": "Hello"}
        with patch("asa.comments.get_token", _mock_token):
            with patch("asa.comments.requests.post") as mock_post:
                mock_post.return_value = _mock_response(data=created)
                result = runner.invoke(cli, [
                    "comment", "add", "task1", "--text", "Hello"
                ])
        assert result.exit_code == 0
        assert "story1" in result.output
        call_kwargs = mock_post.call_args
        body = call_kwargs.kwargs.get("json") or call_kwargs[1].get("json")
        assert body["data"]["text"] == "Hello"


class TestCommentList:
    def test_list(self):
        runner = CliRunner()
        stories = [
            {
                "gid": "s1",
                "type": "comment",
                "created_at": "2026-03-22T10:00:00Z",
                "created_by": {"name": "Alice"},
                "text": "Great work on this task",
            },
            {
                "gid": "s2",
                "type": "system",
                "created_at": "2026-03-22T11:00:00Z",
                "created_by": {"name": "System"},
                "text": "Task moved to Done",
            },
        ]
        with patch("asa.comments.get_token", _mock_token):
            with patch("asa.comments.requests.get") as mock_get:
                mock_get.return_value = _mock_response(data=stories)
                result = runner.invoke(cli, ["comment", "list", "task1"])
        assert result.exit_code == 0
        # Should only show comment-type stories, not system
        assert "Alice" in result.output
        assert "Great work" in result.output
        assert "Task moved" not in result.output


class TestAttachFile:
    def test_upload(self, tmp_path):
        test_file = tmp_path / "test.pdf"
        test_file.write_bytes(b"%PDF-1.4 fake content")

        runner = CliRunner()
        created = {"gid": "att1", "name": "test.pdf"}
        with patch("asa.attachments.get_token", _mock_token):
            with patch("asa.attachments.requests.post") as mock_post:
                mock_post.return_value = _mock_response(data=created)
                result = runner.invoke(cli, [
                    "attach", "add", "task1", "--file", str(test_file)
                ])
        assert result.exit_code == 0
        assert "att1" in result.output
        assert "test.pdf" in result.output
        # Verify multipart upload
        call_kwargs = mock_post.call_args
        assert "files" in call_kwargs.kwargs or "files" in (call_kwargs[1] if len(call_kwargs) > 1 else {})

    def test_file_not_found(self):
        runner = CliRunner()
        with patch("asa.attachments.get_token", _mock_token):
            result = runner.invoke(cli, [
                "attach", "add", "task1", "--file", "/nonexistent/file.pdf"
            ])
        assert result.exit_code != 0 or "not found" in result.output.lower() or "error" in result.output.lower()


class TestAttachUrl:
    def test_url(self):
        runner = CliRunner()
        created = {"gid": "att2", "name": "doc link"}
        with patch("asa.attachments.get_token", _mock_token):
            with patch("asa.attachments.requests.post") as mock_post:
                mock_post.return_value = _mock_response(data=created)
                result = runner.invoke(cli, [
                    "attach", "add", "task1",
                    "--url", "https://example.com/doc",
                    "--name", "doc link",
                ])
        assert result.exit_code == 0
        assert "att2" in result.output


class TestAttachMutualExclusion:
    def test_both_flags(self, tmp_path):
        test_file = tmp_path / "test.txt"
        test_file.write_text("hi")
        runner = CliRunner()
        with patch("asa.attachments.get_token", _mock_token):
            result = runner.invoke(cli, [
                "attach", "add", "task1",
                "--file", str(test_file),
                "--url", "https://example.com",
            ])
        assert result.exit_code != 0 or "mutually exclusive" in result.output.lower() or "error" in result.output.lower()


class TestAttachList:
    def test_list(self):
        runner = CliRunner()
        attachments = [
            {"gid": "a1", "name": "report.pdf", "download_url": "https://dl.example.com/report.pdf", "resource_subtype": "asana"},
            {"gid": "a2", "name": "link", "download_url": None, "resource_subtype": "external"},
        ]
        with patch("asa.attachments.get_token", _mock_token):
            with patch("asa.attachments.requests.get") as mock_get:
                mock_get.return_value = _mock_response(data=attachments)
                result = runner.invoke(cli, ["attach", "list", "task1"])
        assert result.exit_code == 0
        assert "report.pdf" in result.output
        assert "a1" in result.output
