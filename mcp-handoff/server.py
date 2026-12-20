"""Minimal MCP server: read HANDOFF.md and write TASK.md for allow-listed projects.

Tested with mcp 1.30.0 (pinned to 1.x in requirements.txt).

Security model (see README.md):
- Projects come from a fixed allow-list in a JSON config file.
- Only two file names are ever touched: HANDOFF.md (read) and TASK.md (write).
- Symlinks are refused (project root path, and the files).
- Size limits on reads and writes.
- Binds to an address from an environment variable; 0.0.0.0 and :: are refused.
"""

from __future__ import annotations

import json
import os
import stat
import sys
import tempfile
from pathlib import Path

MAX_READ_BYTES = 64 * 1024
MAX_WRITE_BYTES = 16 * 1024
MAX_PROJECTS = 100
HANDOFF_NAME = "HANDOFF.md"
TASK_NAME = "TASK.md"
FORBIDDEN_HOSTS = {"0.0.0.0", "::", "", "0", "[::]"}
DEFAULT_CONFIG = Path(__file__).resolve().parent / "projects.json"


class HandoffError(Exception):
    """Raised for any refused or failed operation."""


def load_projects(config_path: Path) -> dict[str, Path]:
    """Load and validate the allow-list. Names map to absolute paths."""
    try:
        data = json.loads(Path(config_path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise HandoffError(f"cannot load config: {exc}") from exc
    projects = data.get("projects") if isinstance(data, dict) else None
    if not isinstance(projects, dict) or not projects:
        raise HandoffError("config must contain a non-empty 'projects' object")
    if len(projects) > MAX_PROJECTS:
        raise HandoffError("too many projects in config")
    result: dict[str, Path] = {}
    for name, raw in projects.items():
        if not isinstance(raw, str):
            raise HandoffError("project paths must be strings")
        path = Path(raw)
        if not path.is_absolute():
            raise HandoffError(f"path for '{name}' must be absolute")
        result[name] = path
    return result


def _checked_root(projects: dict[str, Path], name: str) -> Path:
    if name not in projects:
        raise HandoffError("unknown project")
    root = projects[name]
    # Refuse any symlink in the path: the real path must equal the lexical path.
    if os.path.realpath(root) != os.path.normpath(root):
        raise HandoffError("project path contains a symlink")
    if not root.is_dir():
        raise HandoffError("project path is not a directory")
    return root


def list_projects_impl(projects: dict[str, Path]) -> list[str]:
    """Return allow-listed project names only (never paths)."""
    return sorted(projects)


def read_handoff_impl(projects: dict[str, Path], name: str) -> str:
    root = _checked_root(projects, name)
    try:
        fd = os.open(root / HANDOFF_NAME, os.O_RDONLY | os.O_NOFOLLOW)
    except OSError as exc:
        raise HandoffError("cannot open HANDOFF.md (missing or symlink)") from exc
    with os.fdopen(fd, "rb") as handle:
        info = os.fstat(handle.fileno())
        if not stat.S_ISREG(info.st_mode):
            raise HandoffError("HANDOFF.md is not a regular file")
        if info.st_size > MAX_READ_BYTES:
            raise HandoffError("HANDOFF.md exceeds size limit")
        raw = handle.read(MAX_READ_BYTES + 1)
    if len(raw) > MAX_READ_BYTES:
        raise HandoffError("HANDOFF.md exceeds size limit")
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise HandoffError("HANDOFF.md is not valid UTF-8") from exc


def write_task_impl(projects: dict[str, Path], name: str, content: str) -> str:
    root = _checked_root(projects, name)
    data = content.encode("utf-8")
    if len(data) > MAX_WRITE_BYTES:
        raise HandoffError("content exceeds size limit")
    if b"\x00" in data:
        raise HandoffError("content contains NUL bytes")
    target = root / TASK_NAME
    if target.is_symlink():
        raise HandoffError("TASK.md is a symlink")
    if target.exists() and not target.is_file():
        raise HandoffError("TASK.md is not a regular file")
    # Write a temp file in the same directory, then atomically replace.
    fd, tmp = tempfile.mkstemp(prefix=".task-", dir=root)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.replace(tmp, target)
    except OSError as exc:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise HandoffError("write failed") from exc
    return f"wrote {len(data)} bytes to TASK.md"


def resolve_bind(env: dict[str, str]) -> tuple[str, int]:
    """Bind address comes from MCP_HANDOFF_HOST (default 127.0.0.1)."""
    host = env.get("MCP_HANDOFF_HOST", "127.0.0.1").strip()
    if host in FORBIDDEN_HOSTS:
        raise HandoffError("refusing to bind to a wildcard address")
    try:
        port = int(env.get("MCP_HANDOFF_PORT", "8765"))
    except ValueError as exc:
        raise HandoffError("MCP_HANDOFF_PORT must be an integer") from exc
    if not 1024 <= port <= 65535:
        raise HandoffError("MCP_HANDOFF_PORT must be 1024-65535")
    return host, port


def build_app(projects: dict[str, Path], host: str, port: int):
    from mcp.server.fastmcp import FastMCP

    app = FastMCP("handoff", host=host, port=port)

    @app.tool()
    def list_projects() -> list[str]:
        """List allow-listed project names."""
        return list_projects_impl(projects)

    @app.tool()
    def read_handoff(project: str) -> str:
        """Read HANDOFF.md of an allow-listed project."""
        return read_handoff_impl(projects, project)

    @app.tool()
    def write_task(project: str, content: str) -> str:
        """Write TASK.md of an allow-listed project (overwrites)."""
        return write_task_impl(projects, project, content)

    return app


def main() -> int:
    config = Path(os.environ.get("MCP_HANDOFF_CONFIG", str(DEFAULT_CONFIG)))
    try:
        projects = load_projects(config)
        host, port = resolve_bind(dict(os.environ))
    except HandoffError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    build_app(projects, host, port).run(transport="streamable-http")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
