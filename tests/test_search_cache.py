"""Tests for search and name-based lookup cache."""

import json
from pathlib import Path
from unittest.mock import patch, MagicMock

from click.testing import CliRunner

from asa.cli import cli
from asa.cache import CacheStore, resolve_project, resolve_section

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


ME_RESPONSE = {"gid": "12345", "workspaces": [{"gid": "ws1"}]}


class TestSearch:
    def test_basic(self):
        runner = CliRunner()
        tasks = [
            {"gid": "t1", "name": "Fix login bug", "completed": False, "due_on": None},
            {"gid": "t2", "name": "Login page redesign", "completed": True, "due_on": "2026-04-01"},
        ]
        with patch("asa.search.get_token", _mock_token):
            with patch("asa.cache.get_token", _mock_token):
                with patch("asa.search.requests.get") as mock_get:
                    mock_get.side_effect = [
                        _mock_response(data=ME_RESPONSE),  # /users/me
                        _mock_response(data=tasks),  # search
                    ]
                    result = runner.invoke(cli, ["search", "login"])
        assert result.exit_code == 0
        assert "Fix login bug" in result.output
        assert "Login page redesign" in result.output

    def test_with_filters(self):
        runner = CliRunner()
        with patch("asa.search.get_token", _mock_token):
            with patch("asa.cache.get_token", _mock_token):
                with patch("asa.search.requests.get") as mock_get:
                    mock_get.side_effect = [
                        _mock_response(data=ME_RESPONSE),
                        _mock_response(data=[]),
                    ]
                    result = runner.invoke(cli, [
                        "search", "test", "--project", "12345", "--no-completed"
                    ])
        assert result.exit_code == 0
        # Verify the search call included filters
        search_call = mock_get.call_args_list[1]
        params = search_call.kwargs.get("params") or search_call[1].get("params")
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
        """All-digit string returned as-is, no API call."""
        result = resolve_project("12345")
        assert result == "12345"

    def test_cache_hit(self, tmp_path):
        cache = CacheStore(path=tmp_path / "cache.json")
        cache.projects["HouseOps"] = "proj1"
        cache.save()

        result = resolve_project("HouseOps", cache=cache)
        assert result == "proj1"

    def test_cache_miss_fetches(self, tmp_path):
        cache = CacheStore(path=tmp_path / "cache.json")
        projects_data = [
            {"gid": "p1", "name": "HouseOps"},
            {"gid": "p2", "name": "Taxes"},
        ]
        with patch("asa.cache.get_token", _mock_token):
            with patch("asa.cache.requests.get") as mock_get:
                mock_get.side_effect = [
                    _mock_response(data=ME_RESPONSE),
                    _mock_response(data=projects_data),
                ]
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

        result = resolve_section("To Do", "proj1", cache=cache)
        assert result == "sec1"


class TestCacheClearCommand:
    def test_clear(self, tmp_path):
        runner = CliRunner()
        result = runner.invoke(cli, ["cache", "clear"])
        assert result.exit_code == 0
        assert "cleared" in result.output.lower()


class TestTaskListWithName:
    def test_resolves_name(self, tmp_path):
        """task list with a project name resolves via cache."""
        runner = CliRunner()

        tasks = [{"gid": "t1", "name": "Test", "completed": False, "due_on": None}]

        # Pre-populate cache so no API calls needed for resolution
        cache_path = tmp_path / "cache.json"
        cache_path.write_text(json.dumps({
            "projects": {"HouseOps": "99999"},
            "sections": {},
        }))

        with patch("asa.tasks.get_token", _mock_token):
            with patch("asa.cache.get_token", _mock_token):
                with patch("asa.cache.CACHE_PATH", cache_path):
                    with patch("asa.tasks.requests.get") as task_get:
                        task_get.return_value = _mock_response(data=tasks)
                        result = runner.invoke(cli, ["task", "list", "HouseOps"])

        assert result.exit_code == 0
        assert "Test" in result.output
        # Verify the resolved GID was used in the API call
        call_kwargs = task_get.call_args
        params = call_kwargs.kwargs.get("params") or call_kwargs[1].get("params")
        assert params["project"] == "99999"


import pytest
