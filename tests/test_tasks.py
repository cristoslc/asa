"""Tests for asa task commands."""

import json
from unittest.mock import patch, MagicMock

from click.testing import CliRunner

from asa.cli import cli

MOCK_TOKEN = "test-pat"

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


def _mock_tasks_api(get_tasks=None, get_task=None, create_task=None,
                     update_task=None, delete_task=None):
    api = MagicMock()
    if get_tasks is not None:
        api.get_tasks.return_value = iter(get_tasks)
    if get_task is not None:
        api.get_task.return_value = get_task
    if create_task is not None:
        api.create_task.return_value = create_task
    if update_task is not None:
        api.update_task.return_value = update_task
    if delete_task is not None:
        api.delete_task.return_value = delete_task
    return api


def _mock_sections_api():
    api = MagicMock()
    api.add_task_for_section.return_value = {}
    return api


class TestTaskList:
    def test_returns_tasks(self):
        runner = CliRunner()
        api = _mock_tasks_api(get_tasks=SAMPLE_TASKS)
        with patch("asa.tasks.get_tasks_api", return_value=api):
            with patch("asa.tasks.resolve_project", return_value="12345"):
                result = runner.invoke(cli, ["task", "list", "12345"])
        assert result.exit_code == 0
        assert "111" in result.output
        assert "Buy milk" in result.output
        assert "222" in result.output

    def test_list_json(self):
        runner = CliRunner()
        api = _mock_tasks_api(get_tasks=SAMPLE_TASKS)
        with patch("asa.tasks.get_tasks_api", return_value=api):
            with patch("asa.tasks.resolve_project", return_value="12345"):
                result = runner.invoke(cli, ["task", "list", "12345", "--json"])
        assert result.exit_code == 0
        parsed = json.loads(result.output)
        assert len(parsed) == 2
        assert parsed[0]["gid"] == "111"


class TestTaskListBySection:
    def test_by_section(self):
        runner = CliRunner()
        sections = [
            {"gid": "s1", "name": "To Do"},
            {"gid": "s2", "name": "Done"},
        ]
        tasks_s1 = [{"gid": "t1", "name": "Task A", "completed": False, "due_on": None}]
        tasks_s2 = [{"gid": "t2", "name": "Task B", "completed": True, "due_on": None}]

        sections_api = MagicMock()
        sections_api.get_sections_for_project.return_value = iter(sections)

        tasks_api = MagicMock()
        tasks_api.get_tasks.side_effect = [iter(tasks_s1), iter(tasks_s2)]

        with patch("asa.tasks.get_sections_api", return_value=sections_api):
            with patch("asa.tasks.get_tasks_api", return_value=tasks_api):
                with patch("asa.tasks.resolve_project", return_value="12345"):
                    result = runner.invoke(cli, ["task", "list", "12345", "--by-section"])
        assert result.exit_code == 0
        assert "## To Do" in result.output
        assert "## Done" in result.output
        assert "Task A" in result.output
        assert "Task B" in result.output


class TestTaskGet:
    def test_shows_details(self):
        runner = CliRunner()
        api = _mock_tasks_api(get_task=SAMPLE_TASK)
        with patch("asa.tasks.get_tasks_api", return_value=api):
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
        api = _mock_tasks_api(create_task=created)
        with patch("asa.tasks.get_tasks_api", return_value=api):
            with patch("asa.tasks.resolve_project", return_value="12345"):
                result = runner.invoke(cli, [
                    "task", "create", "--name", "New task", "--project", "12345"
                ])
        assert result.exit_code == 0
        assert "333" in result.output
        assert "New task" in result.output
        # Verify the API call
        call_args = api.create_task.call_args
        body = call_args[0][0]  # first positional arg
        assert body["data"]["name"] == "New task"
        assert body["data"]["projects"] == ["12345"]

    def test_create_full(self):
        runner = CliRunner()
        created = {"gid": "444", "name": "Full task"}
        api = _mock_tasks_api(create_task=created)
        with patch("asa.tasks.get_tasks_api", return_value=api):
            with patch("asa.tasks.resolve_project", return_value="12345"):
                result = runner.invoke(cli, [
                    "task", "create",
                    "--name", "Full task",
                    "--project", "12345",
                    "--assignee", "me",
                    "--due", "2026-05-01",
                    "--notes", "Detailed notes here",
                ])
        assert result.exit_code == 0
        call_args = api.create_task.call_args
        body = call_args[0][0]
        assert body["data"]["assignee"] == "me"
        assert body["data"]["due_on"] == "2026-05-01"
        assert body["data"]["notes"] == "Detailed notes here"


class TestTaskUpdate:
    def test_update_single_field(self):
        runner = CliRunner()
        updated = {"gid": "111", "name": "Renamed"}
        api = _mock_tasks_api(update_task=updated)
        with patch("asa.tasks.get_tasks_api", return_value=api):
            result = runner.invoke(cli, [
                "task", "update", "111", "--name", "Renamed"
            ])
        assert result.exit_code == 0
        assert "Renamed" in result.output
        call_args = api.update_task.call_args
        body = call_args[0][0]
        assert body["data"] == {"name": "Renamed"}

    def test_update_completed(self):
        runner = CliRunner()
        updated = {"gid": "111", "name": "Done task"}
        api = _mock_tasks_api(update_task=updated)
        with patch("asa.tasks.get_tasks_api", return_value=api):
            result = runner.invoke(cli, [
                "task", "update", "111", "--completed"
            ])
        assert result.exit_code == 0
        call_args = api.update_task.call_args
        body = call_args[0][0]
        assert body["data"]["completed"] is True


class TestTaskDelete:
    def test_delete_with_confirm(self):
        runner = CliRunner()
        api = _mock_tasks_api(delete_task=None)
        with patch("asa.tasks.get_tasks_api", return_value=api):
            result = runner.invoke(cli, ["task", "delete", "111"], input="y\n")
        assert result.exit_code == 0
        assert "Deleted" in result.output

    def test_delete_force(self):
        runner = CliRunner()
        api = _mock_tasks_api(delete_task=None)
        with patch("asa.tasks.get_tasks_api", return_value=api):
            result = runner.invoke(cli, ["task", "delete", "111", "--force"])
        assert result.exit_code == 0
        assert "Deleted" in result.output
