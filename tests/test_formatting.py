"""Tests for shared formatting module."""

import json

from asa.formatting import (
    format_task,
    format_project,
    format_section,
    format_comment,
    format_attachment,
    output,
    output_list,
    truncate,
)


class TestTruncate:
    def test_short_text(self):
        assert truncate("hello", 80) == "hello"

    def test_long_text(self):
        long = "a" * 100
        result = truncate(long, 80)
        assert len(result) == 80
        assert result.endswith("…")

    def test_exact_length(self):
        text = "a" * 80
        assert truncate(text, 80) == text


class TestFormatTask:
    def test_compact(self):
        t = {"gid": "123", "name": "Buy milk", "completed": False, "due_on": None}
        result = format_task(t)
        assert "123" in result
        assert "open" in result
        assert "Buy milk" in result

    def test_with_due(self):
        t = {"gid": "123", "name": "Buy milk", "completed": True, "due_on": "2026-04-01"}
        result = format_task(t)
        assert "done" in result
        assert "2026-04-01" in result

    def test_tab_separated(self):
        t = {"gid": "123", "name": "Test", "completed": False, "due_on": None}
        result = format_task(t)
        assert "\t" in result


class TestFormatProject:
    def test_compact(self):
        p = {"gid": "456", "name": "HouseOps"}
        result = format_project(p)
        assert "456" in result
        assert "HouseOps" in result
        assert "\t" in result


class TestFormatSection:
    def test_compact(self):
        s = {"gid": "789", "name": "To Do"}
        result = format_section(s)
        assert "789" in result
        assert "To Do" in result


class TestFormatComment:
    def test_compact(self):
        c = {
            "gid": "c1",
            "created_at": "2026-03-22T10:00:00Z",
            "created_by": {"name": "Alice"},
            "text": "Great work!",
        }
        result = format_comment(c)
        assert "c1" in result
        assert "Alice" in result
        assert "Great work" in result


class TestFormatAttachment:
    def test_compact(self):
        a = {"gid": "a1", "name": "report.pdf", "download_url": "https://example.com/report.pdf"}
        result = format_attachment(a)
        assert "a1" in result
        assert "report.pdf" in result


class TestOutputList:
    def test_json_mode(self, capsys):
        items = [{"gid": "1"}, {"gid": "2"}]
        output_list(items, str, as_json=True)
        captured = capsys.readouterr()
        parsed = json.loads(captured.out)
        assert len(parsed) == 2

    def test_empty_list(self, capsys):
        output_list([], str, as_json=False, empty_msg="Nothing here.")
        captured = capsys.readouterr()
        assert "Nothing here." in captured.out
