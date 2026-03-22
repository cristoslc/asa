"""Tests for sections and projects commands."""

import json
from unittest.mock import patch, MagicMock

from click.testing import CliRunner

from asa.cli import cli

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


class TestSections:
    def test_sections_list(self):
        runner = CliRunner()
        api = MagicMock()
        api.get_sections_for_project.return_value = iter(SAMPLE_SECTIONS)
        with patch("asa.sections.get_sections_api", return_value=api):
            with patch("asa.sections.resolve_project", return_value="12345"):
                result = runner.invoke(cli, ["sections", "12345"])
        assert result.exit_code == 0
        assert "sec1" in result.output
        assert "To Do" in result.output
        assert "In Progress" in result.output

    def test_sections_list_json(self):
        runner = CliRunner()
        api = MagicMock()
        api.get_sections_for_project.return_value = iter(SAMPLE_SECTIONS)
        with patch("asa.sections.get_sections_api", return_value=api):
            with patch("asa.sections.resolve_project", return_value="12345"):
                result = runner.invoke(cli, ["sections", "12345", "--json"])
        assert result.exit_code == 0
        parsed = json.loads(result.output)
        assert len(parsed) == 3


class TestTaskMove:
    def test_move(self):
        runner = CliRunner()
        api = MagicMock()
        api.add_task_for_section.return_value = {}
        with patch("asa.tasks.get_sections_api", return_value=api):
            result = runner.invoke(cli, [
                "task", "move", "task1", "--section", "sec2"
            ])
        assert result.exit_code == 0
        assert "Moved" in result.output
        call_args = api.add_task_for_section.call_args
        assert call_args[0][0] == "sec2"  # section_gid
        assert call_args[0][1]["body"]["data"]["task"] == "task1"


class TestProjects:
    def test_projects_list(self):
        runner = CliRunner()
        users_api = MagicMock()
        users_api.get_user.return_value = {"workspaces": [{"gid": "ws1"}]}
        projects_api = MagicMock()
        projects_api.get_projects.return_value = iter(SAMPLE_PROJECTS)
        with patch("asa.projects.get_users_api", return_value=users_api):
            with patch("asa.projects.get_projects_api", return_value=projects_api):
                result = runner.invoke(cli, ["projects"])
        assert result.exit_code == 0
        assert "HouseOps" in result.output
        assert "Active" in result.output
        # Archived projects should be filtered
        assert "Old Project" not in result.output

    def test_projects_list_json(self):
        runner = CliRunner()
        users_api = MagicMock()
        users_api.get_user.return_value = {"workspaces": [{"gid": "ws1"}]}
        projects_api = MagicMock()
        projects_api.get_projects.return_value = iter(SAMPLE_PROJECTS)
        with patch("asa.projects.get_users_api", return_value=users_api):
            with patch("asa.projects.get_projects_api", return_value=projects_api):
                result = runner.invoke(cli, ["projects", "--json"])
        assert result.exit_code == 0
        parsed = json.loads(result.output)
        assert len(parsed) == 2


class TestTaskCreateWithSection:
    def test_create_with_section(self):
        runner = CliRunner()
        created = {"gid": "new1", "name": "Sectioned task"}
        tasks_api = MagicMock()
        tasks_api.create_task.return_value = created
        sections_api = MagicMock()
        sections_api.add_task_for_section.return_value = {}
        with patch("asa.tasks.get_tasks_api", return_value=tasks_api):
            with patch("asa.tasks.get_sections_api", return_value=sections_api):
                with patch("asa.tasks.resolve_project", return_value="12345"):
                    with patch("asa.tasks.resolve_section", return_value="67890"):
                        result = runner.invoke(cli, [
                            "task", "create",
                            "--name", "Sectioned task",
                            "--project", "12345",
                            "--section", "67890",
                        ])
        assert result.exit_code == 0
        assert "new1" in result.output
        # Verify section addTask was called
        sections_api.add_task_for_section.assert_called_once()
