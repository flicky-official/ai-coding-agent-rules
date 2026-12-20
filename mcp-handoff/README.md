# mcp-handoff

A minimal MCP server with three tools and nothing else:

| Tool | What it does |
| --- | --- |
| `list_projects` | Returns allow-listed project names (never paths). |
| `read_handoff(project)` | Reads `HANDOFF.md` in that project. Nothing else can be read. |
| `write_task(project, content)` | Writes `TASK.md` in that project. Nothing else can be written. |

Tested with `mcp` 1.30.0 on Python 3.14. `requirements.txt` pins `mcp>=1.0,<2`.

## Run it

```sh
python3 -m venv .venv
.venv/bin/pip install -r mcp-handoff/requirements.txt
cp mcp-handoff/projects.example.json mcp-handoff/projects.json
# edit projects.json: absolute paths of your own projects
MCP_HANDOFF_HOST=127.0.0.1 MCP_HANDOFF_PORT=8765 .venv/bin/python mcp-handoff/server.py
```

Settings (environment variables):

- `MCP_HANDOFF_CONFIG`: path to the config file (default: `projects.json` next to `server.py`).
- `MCP_HANDOFF_HOST`: bind address (default `127.0.0.1`). `0.0.0.0`, `::` and empty are refused.
- `MCP_HANDOFF_PORT`: port, 1024-65535 (default `8765`).

The server uses the streamable HTTP transport at `/mcp`. `projects.json` is gitignored.

## Security model

- **Allow-list.** Only projects named in the config file can be reached. Callers pass a name, never a path.
- **Fixed file names.** Read is `HANDOFF.md` only. Write is `TASK.md` only.
- **No symlinks.** A project path containing a symlink is refused. `HANDOFF.md` is opened with `O_NOFOLLOW`. A `TASK.md` that is a symlink is refused.
- **Size limits.** Reads up to 64 KiB, writes up to 16 KiB. Writes are atomic (temp file, then replace).
- **Bind address.** Comes from an environment variable and defaults to loopback. Wildcard addresses are refused.

Not covered (honest limits):

- **No authentication.** Anyone who can reach the port can use the tools. Keep it on loopback, or put it behind something that authenticates.
- **Overwrites.** `write_task` replaces any existing `TASK.md`.
- **Race window.** The symlink checks happen before the write, not atomically with it. Someone with write access to the project directory could swap in a symlink in between. Use it only on directories you control. UNVERIFIED: this race was not tested.
- **Content is not scanned.** `HANDOFF.md` text goes to the agent as data, so treat it as untrusted.

## Test

```sh
cd mcp-handoff
../.venv/bin/python test_server.py
```
