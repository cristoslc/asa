"""Tests for asa task commands."""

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
    mock.json.return_value = {"data": data or []}
    mock.text = json.dumps({"data": data or []})
    mock.raise_for_status = MagicMock()
    if status_code >= 400:
        mock.raise_for_status.side_effect = Exception(f"HTTP {status_code}")
    return mock


SAMPLE_TASKS = [
    {"gid": "111", "name": "Buy milk", "completed": False, "due_on": "2026-04-01"},
    {"gid": "222", "name": "Fix bug", "completed": True, "due_on": None},
]

SAMPLE_TASK = {
    "gid": "111",
    "name": "Buy milk",
    "completed": False,
    "due_on": "2026-04-01",
    "notes": "Whole milk from Costco",
    "assignee": {"name": "Test User"},
    "projects": [{"name": "HouseOps"}],
}


class TestTaskList:
    def test_returns_tasks(self):
        runner = CliRunner()
        with patch("asa.tasks.get_token", _mock_token):
            with patch("asa.tasks.requests.get") as mock_get:
                mock_get.return_value = _mock_response(data=SAMPLE_TASKS)
                result = runner.invoke(cli, ["task", "list", "12345"])
        assert result.exit_code == 0
        assert "111" in result.output
        assert "Buy milk" in result.output
        assert "222" in result.output

    def test_list_json(self):
        runner = CliRunner()
        with patch("asa.tasks.get_token", _mock_token):
            with patch("asa.tasks.requests.get") as mock_get:
                mock_get.return_value = _mock_response(data=SAMPLE_TASKS)
                result = runner.invoke(cli, ["task", "list", "12345", "--json"])
        assert result.exit_code == 0
        parsed = json.loads(result.output)
        assert len(parsed) == 2
        assert parsed[0]["gid"] == "111"


class TestTaskGet:
    def test_shows_details(self):
        runner = CliRunner()
        with patch("asa.tasks.get_token", _mock_token):
            with patch("asa.tasks.requests.get") as mock_get:
                mock_get.return_value = _mock_response(data=SAMPLE_TASK)
                result = runner.invoke(cli, ["task", "get", "111"])
        assert result.exit_code == 0
        assert "111" in result.output
        assert "Buy milk" in result.output
        assert "2026-04-01" in result.output
        assert "Test User" in result.output


class TestTaskCreate:
    def test_create_minimal(self):
        runner = CliRunner()
        created = {"gid": "333", "name": "New task"}
        with patch("asa.tasks.get_token", _mock_token):
            with patch("asa.tasks.requests.post") as mock_post:
                mock_post.return_value = _mock_response(data=created)
                result = runner.invoke(cli, [
                    "task", "create", "--name", "New task", "--project", "12345"
                ])
        assert result.exit_code == 0
        assert "333" in result.output
        assert "New task" in result.output
        # Verify the API call
        call_kwargs = mock_post.call_args
        body = call_kwargs.kwargs.get("json") or call_kwargs[1].get("json")
        assert body["data"]["name"] == "New task"
        assert body["data"]["projects"] == ["12345"]

    def test_create_full(self):
        runner = CliRunner()
        created = {"gid": "444", "name": "Full task"}
        with patch("asa.tasks.get_token", _mock_token):
            with patch("asa.tasks.requests.post") as mock_post:
                mock_post.return_value = _mock_response(data=created)
                result = runner.invoke(cli, [
                    "task", "create",
                    "--name", "Full task",
                    "--project", "12345",
                    "--assignee", "me",
                    "--due", "2026-05-01",
                    "--notes", "Detailed notes here",
                ])
        assert result.exit_code == 0
        call_kwargs = mock_post.call_args
        body = call_kwargs.kwargs.get("json") or call_kwargs[1].get("json")
        assert body["data"]["assignee"] == "me"
        assert body["data"]["due_on"] == "2026-05-01"
        assert body["data"]["notes"] == "Detailed notes here"


class TestTaskUpdate:
    def test_update_single_field(self):
        runner = CliRunner()
        updated = {"gid": "111", "name": "Renamed"}
        with patch("asa.tasks.get_token", _mock_token):
            with patch("asa.tasks.requests.put") as mock_put:
                mock_put.return_value = _mock_response(data=updated)
                result = runner.invoke(cli, [
                    "task", "update", "111", "--name", "Renamed"
                ])
        assert result.exit_code == 0
        assert "Renamed" in result.output
        call_kwargs = mock_put.call_args
        body = call_kwargs.kwargs.get("json") or call_kwargs[1].get("json")
        assert body["data"] == {"name": "Renamed"}

    def test_update_completed(self):
        runner = CliRunner()
        updated = {"gid": "111", "name": "Done task"}
        with patch("asa.tasks.get_token", _mock_token):
            with patch("asa.tasks.requests.put") as mock_put:
                mock_put.return_value = _mock_response(data=updated)
                result = runner.invoke(cli, [
                    "task", "update", "111", "--completed"
                ])
        assert result.exit_code == 0
        call_kwargs = mock_put.call_args
        body = call_kwargs.kwargs.get("json") or call_kwargs[1].get("json")
        assert body["data"]["completed"] is True


class TestTaskDelete:
    def test_delete_with_confirm(self):
        runner = CliRunner()
        with patch("asa.tasks.get_token", _mock_token):
            with patch("asa.tasks.requests.delete") as mock_del:
                mock_del.return_value = _mock_response(data={})
                result = runner.invoke(cli, ["task", "delete", "111"], input="y\n")
        assert result.exit_code == 0
        assert "Deleted" in result.output

    def test_delete_force(self):
        runner = CliRunner()
        with patch("asa.tasks.get_token", _mock_token):
            with patch("asa.tasks.requests.delete") as mock_del:
                mock_del.return_value = _mock_response(data={})
                result = runner.invoke(cli, ["task", "delete", "111", "--force"])
        assert result.exit_code == 0
        assert "Deleted" in result.output
