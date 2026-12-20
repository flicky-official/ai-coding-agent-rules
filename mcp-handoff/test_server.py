"""Tests for server.py. Run: python mcp-handoff/test_server.py"""

from __future__ import annotations

import asyncio
import json
import os
import tempfile
import unittest
from pathlib import Path

import server as s


class ServerTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        # realpath: the temp dir itself may sit under a symlink on some systems
        self.base = Path(os.path.realpath(self._tmp.name))
        self.proj = self.base / "proj"
        self.proj.mkdir()
        (self.proj / "HANDOFF.md").write_text("# hello\n", encoding="utf-8")
        self.projects = {"demo": self.proj}

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_list_projects_names_only(self) -> None:
        self.assertEqual(s.list_projects_impl(self.projects), ["demo"])

    def test_read_handoff_ok(self) -> None:
        self.assertEqual(s.read_handoff_impl(self.projects, "demo"), "# hello\n")

    def test_unknown_project_refused(self) -> None:
        with self.assertRaises(s.HandoffError):
            s.read_handoff_impl(self.projects, "../etc")

    def test_read_symlink_refused(self) -> None:
        (self.proj / "HANDOFF.md").unlink()
        (self.base / "other.md").write_text("secret", encoding="utf-8")
        os.symlink(self.base / "other.md", self.proj / "HANDOFF.md")
        with self.assertRaises(s.HandoffError):
            s.read_handoff_impl(self.projects, "demo")

    def test_read_too_big_refused(self) -> None:
        big = "x" * (s.MAX_READ_BYTES + 1)
        (self.proj / "HANDOFF.md").write_text(big, encoding="utf-8")
        with self.assertRaises(s.HandoffError):
            s.read_handoff_impl(self.projects, "demo")

    def test_symlinked_project_root_refused(self) -> None:
        link = self.base / "link"
        os.symlink(self.proj, link)
        with self.assertRaises(s.HandoffError):
            s.read_handoff_impl({"demo": link}, "demo")

    def test_write_task_ok(self) -> None:
        s.write_task_impl(self.projects, "demo", "# TASK\n")
        self.assertEqual((self.proj / "TASK.md").read_text(), "# TASK\n")
        leftovers = [p.name for p in self.proj.iterdir() if p.name.startswith(".task-")]
        self.assertEqual(leftovers, [])

    def test_write_task_too_big_refused(self) -> None:
        with self.assertRaises(s.HandoffError):
            s.write_task_impl(self.projects, "demo", "x" * (s.MAX_WRITE_BYTES + 1))
        self.assertFalse((self.proj / "TASK.md").exists())

    def test_write_task_symlink_refused(self) -> None:
        target = self.base / "victim.txt"
        target.write_text("keep", encoding="utf-8")
        os.symlink(target, self.proj / "TASK.md")
        with self.assertRaises(s.HandoffError):
            s.write_task_impl(self.projects, "demo", "overwrite")
        self.assertEqual(target.read_text(), "keep")

    def test_bind_default_and_refusals(self) -> None:
        self.assertEqual(s.resolve_bind({}), ("127.0.0.1", 8765))
        for bad in ("0.0.0.0", "::", ""):
            with self.assertRaises(s.HandoffError):
                s.resolve_bind({"MCP_HANDOFF_HOST": bad})
        with self.assertRaises(s.HandoffError):
            s.resolve_bind({"MCP_HANDOFF_PORT": "80"})

    def test_config_relative_path_refused(self) -> None:
        cfg = self.base / "c.json"
        cfg.write_text(json.dumps({"projects": {"a": "relative/dir"}}))
        with self.assertRaises(s.HandoffError):
            s.load_projects(cfg)

    def test_example_config_loads(self) -> None:
        example = Path(__file__).resolve().parent / "projects.example.json"
        self.assertIn("todo-api", s.load_projects(example))

    def test_exactly_three_tools(self) -> None:
        app = s.build_app(self.projects, "127.0.0.1", 8765)
        tools = asyncio.run(app.list_tools())
        self.assertEqual(
            sorted(t.name for t in tools),
            ["list_projects", "read_handoff", "write_task"],
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
