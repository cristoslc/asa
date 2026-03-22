"""Tests for sections and projects commands."""

import json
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


SAMPLE_SECTIONS = [
    {"gid": "sec1", "name": "To Do"},
    {"gid": "sec2", "name": "In Progress"},
    {"gid": "sec3", "name": "Done"},
]

SAMPLE_PROJECTS = [
    {"gid": "proj1", "name": "HouseOps", "archived": False},
    {"gid": "proj2", "name": "Old Project", "archived": True},
    {"gid": "proj3", "name": "Active", "archived": False},
]

ME_RESPONSE = {
    "gid": "12345",
    "workspaces": [{"gid": "ws1"}],
}


class TestSections:
    def test_sections_list(self):
        runner = CliRunner()
        with patch("asa.sections.get_token", _mock_token):
            with patch("asa.sections.requests.get") as mock_get:
                mock_get.return_value = _mock_response(data=SAMPLE_SECTIONS)
                result = runner.invoke(cli, ["sections", "12345"])
        assert result.exit_code == 0
        assert "sec1" in result.output
        assert "To Do" in result.output
        assert "In Progress" in result.output

    def test_sections_list_json(self):
        runner = CliRunner()
        with patch("asa.sections.get_token", _mock_token):
            with patch("asa.sections.requests.get") as mock_get:
                mock_get.return_value = _mock_response(data=SAMPLE_SECTIONS)
                result = runner.invoke(cli, ["sections", "12345", "--json"])
        assert result.exit_code == 0
        parsed = json.loads(result.output)
        assert len(parsed) == 3


class TestTaskMove:
    def test_move(self):
        runner = CliRunner()
        with patch("asa.tasks.get_token", _mock_token):
            with patch("asa.tasks.requests.post") as mock_post:
                mock_post.return_value = _mock_response(data={})
                result = runner.invoke(cli, [
                    "task", "move", "task1", "--section", "sec2"
                ])
        assert result.exit_code == 0
        assert "Moved" in result.output
        call_kwargs = mock_post.call_args
        body = call_kwargs.kwargs.get("json") or call_kwargs[1].get("json")
        assert body["data"]["task"] == "task1"


class TestProjects:
    def test_projects_list(self):
        runner = CliRunner()
        with patch("asa.projects.get_token", _mock_token):
            with patch("asa.projects.requests.get") as mock_get:
                # First call: /users/me, second call: /projects
                mock_get.side_effect = [
                    _mock_response(data=ME_RESPONSE),
                    _mock_response(data=SAMPLE_PROJECTS),
                ]
                result = runner.invoke(cli, ["projects"])
        assert result.exit_code == 0
        assert "HouseOps" in result.output
        assert "Active" in result.output
        # Archived projects should be filtered
        assert "Old Project" not in result.output

    def test_projects_list_json(self):
        runner = CliRunner()
        with patch("asa.projects.get_token", _mock_token):
            with patch("asa.projects.requests.get") as mock_get:
                mock_get.side_effect = [
                    _mock_response(data=ME_RESPONSE),
                    _mock_response(data=SAMPLE_PROJECTS),
                ]
                result = runner.invoke(cli, ["projects", "--json"])
        assert result.exit_code == 0
        parsed = json.loads(result.output)
        # Should only have non-archived
        assert len(parsed) == 2


class TestTaskCreateWithSection:
    def test_create_with_section(self):
        """Create task with --section triggers both create and addTask calls."""
        runner = CliRunner()
        created = {"gid": "new1", "name": "Sectioned task"}
        with patch("asa.tasks.get_token", _mock_token):
            with patch("asa.tasks.requests.post") as mock_post:
                # First call: create task, second call: addTask to section
                mock_post.side_effect = [
                    _mock_response(data=created),
                    _mock_response(data={}),
                ]
                result = runner.invoke(cli, [
                    "task", "create",
                    "--name", "Sectioned task",
                    "--project", "12345",
                    "--section", "67890",
                ])
        assert result.exit_code == 0
        assert "new1" in result.output
        # Should have made 2 POST calls
        assert mock_post.call_count == 2
        # Second call should be addTask
        second_call = mock_post.call_args_list[1]
        assert "addTask" in second_call.args[0] or "addTask" in str(second_call)
