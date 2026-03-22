"""Tests for search and name-based lookup cache."""

import json
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest
from click.testing import CliRunner

from asa.cli import cli
from asa.cache import CacheStore, resolve_project, resolve_section


class TestSearch:
    def test_basic(self):
        runner = CliRunner()
        tasks = [
            {"gid": "t1", "name": "Fix login bug", "completed": False, "due_on": None},
            {"gid": "t2", "name": "Login page redesign", "completed": True, "due_on": "2026-04-01"},
        ]
        users_api = MagicMock()
        users_api.get_user.return_value = {"workspaces": [{"gid": "ws1"}]}
        tasks_api = MagicMock()
        tasks_api.search_tasks_for_workspace.return_value = iter(tasks)
        with patch("asa.search.get_users_api", return_value=users_api):
            with patch("asa.search.get_tasks_api", return_value=tasks_api):
                result = runner.invoke(cli, ["search", "login"])
        assert result.exit_code == 0
        assert "Fix login bug" in result.output
        assert "Login page redesign" in result.output

    def test_with_filters(self):
        runner = CliRunner()
        users_api = MagicMock()
        users_api.get_user.return_value = {"workspaces": [{"gid": "ws1"}]}
        tasks_api = MagicMock()
        tasks_api.search_tasks_for_workspace.return_value = iter([])
        with patch("asa.search.get_users_api", return_value=users_api):
            with patch("asa.search.get_tasks_api", return_value=tasks_api):
                with patch("asa.search.resolve_project", return_value="12345"):
                    result = runner.invoke(cli, [
                        "search", "test", "--project", "12345", "--no-completed"
                    ])
        assert result.exit_code == 0
        call_args = tasks_api.search_tasks_for_workspace.call_args
        params = call_args[0][1]  # second positional arg is the opts dict
        assert params["projects.any"] == "12345"
        assert params["completed"] == "false"


class TestCacheStore:
    def test_load_empty(self, tmp_path):
        cache = CacheStore(path=tmp_path / "cache.json")
        assert cache.projects == {}
        assert cache.sections == {}

    def test_save_and_reload(self, tmp_path):
        path = tmp_path / "cache.json"
        cache = CacheStore(path=path)
        cache.projects["HouseOps"] = "proj1"
        cache.sections["proj1:To Do"] = "sec1"
        cache.save()

        cache2 = CacheStore(path=path)
        assert cache2.projects["HouseOps"] == "proj1"
        assert cache2.sections["proj1:To Do"] == "sec1"

    def test_clear(self, tmp_path):
        path = tmp_path / "cache.json"
        cache = CacheStore(path=path)
        cache.projects["Test"] = "123"
        cache.save()
        assert path.is_file()

        cache.clear()
        assert not path.is_file()


class TestResolveProject:
    def test_gid_passthrough(self):
        assert resolve_project("12345") == "12345"

    def test_cache_hit(self, tmp_path):
        cache = CacheStore(path=tmp_path / "cache.json")
        cache.projects["HouseOps"] = "proj1"
        cache.save()
        assert resolve_project("HouseOps", cache=cache) == "proj1"

    def test_cache_miss_fetches(self, tmp_path):
        cache = CacheStore(path=tmp_path / "cache.json")
        projects_data = [
            {"gid": "p1", "name": "HouseOps"},
            {"gid": "p2", "name": "Taxes"},
        ]
        users_api = MagicMock()
        users_api.get_user.return_value = {"workspaces": [{"gid": "ws1"}]}
        projects_api = MagicMock()
        projects_api.get_projects.return_value = iter(projects_data)
        with patch("asa.cache.get_users_api", return_value=users_api):
            with patch("asa.cache.get_projects_api", return_value=projects_api):
                result = resolve_project("HouseOps", cache=cache)
        assert result == "p1"
        assert cache.projects["HouseOps"] == "p1"

    def test_ambiguous(self, tmp_path):
        cache = CacheStore(path=tmp_path / "cache.json")
        cache.projects["My Project A"] = "p1"
        cache.projects["My Project B"] = "p2"
        cache.save()
        with pytest.raises(SystemExit):
            resolve_project("My Project", cache=cache)


class TestResolveSection:
    def test_gid_passthrough(self):
        assert resolve_section("99999", "proj1") == "99999"

    def test_cache_hit(self, tmp_path):
        cache = CacheStore(path=tmp_path / "cache.json")
        cache.sections["proj1:To Do"] = "sec1"
        cache.save()
        assert resolve_section("To Do", "proj1", cache=cache) == "sec1"


class TestCacheClearCommand:
    def test_clear(self):
        runner = CliRunner()
        result = runner.invoke(cli, ["cache", "clear"])
        assert result.exit_code == 0
        assert "cleared" in result.output.lower()


class TestTaskListWithName:
    def test_resolves_name(self, tmp_path):
        runner = CliRunner()
        tasks = [{"gid": "t1", "name": "Test", "completed": False, "due_on": None}]

        cache_path = tmp_path / "cache.json"
        cache_path.write_text(json.dumps({
            "projects": {"HouseOps": "99999"},
            "sections": {},
        }))

        tasks_api = MagicMock()
        tasks_api.get_tasks.return_value = iter(tasks)
        with patch("asa.tasks.get_tasks_api", return_value=tasks_api):
            with patch("asa.cache.CACHE_PATH", cache_path):
                result = runner.invoke(cli, ["task", "list", "HouseOps"])

        assert result.exit_code == 0
        assert "Test" in result.output
        # Verify the resolved GID was used
        call_args = tasks_api.get_tasks.call_args
        params = call_args[0][0]
        assert params["project"] == "99999"
