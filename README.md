# ai-coding-agent-rules

![license](https://img.shields.io/badge/license-MIT-6fe3f5?style=flat-square&labelColor=101318)

A safe, repeatable workflow for AI coding agents (Cline-style): a generic rule set, a file-based handoff loop, and a small MCP tool server that can read `HANDOFF.md` and write `TASK.md` for a fixed list of projects.

![architecture](docs/architecture.svg)

## Contents

- `rules/global-safety.md`: generic rules (scope, git, secrets, ask-first, loops, verification, communication).
- `templates/`: blank `HANDOFF.md` and `TASK.md`.
- `examples/`: filled-in examples for a made-up project, "todo-api".
- `mcp-handoff/`: the MCP server, its config example, tests and security model.
- `docs/workflow.md`: the loop in words.

## Quickstart

1. Copy `rules/global-safety.md` into your agent's global rules.
2. Copy `templates/HANDOFF.md` into your project root. Write `TASK.md` from `templates/TASK.md`. Both stay out of public git if they hold private detail (`TASK.md` is gitignored here).
3. Tell the agent: "next". It does one milestone, commits locally, updates `HANDOFF.md`, and stops.
4. Optional, the tool server:

```sh
python3 -m venv .venv
.venv/bin/pip install -r mcp-handoff/requirements.txt
cp mcp-handoff/projects.example.json mcp-handoff/projects.json   # then edit paths
.venv/bin/python mcp-handoff/server.py                           # binds 127.0.0.1:8765
```

Details and the security model: [mcp-handoff/README.md](mcp-handoff/README.md).

## Design decisions and tradeoffs

| Decision | Why | Tradeoff |
| --- | --- | --- |
| State lives in `HANDOFF.md`, not chat | Survives long or lost sessions; reviewable | The agent must keep it accurate; stale files mislead |
| One milestone per run, one commit each | Small diffs, easy review and rollback | More round trips |
| Stop after the same error twice or 15 calls | Caps cost and runaway loops | May stop before a fix that was close |
| Server has three fixed tools | Small attack surface | Cannot do anything else, by design |
| Fixed file names and an allow-list | Callers never supply paths | Config must be edited to add projects |
| Refuse symlinks and wildcard bind | Blocks easy escapes and exposure | Legitimate symlinked setups are refused |
| No authentication in the server | Keeps it minimal | Must stay on loopback or sit behind something that authenticates |
| Labels VERIFIED / UNVERIFIED / UNKNOWN | Makes claims checkable | Only as honest as the agent |

## Claims

Only what was actually run in this repository's build session.

| Claim | Status | Evidence |
| --- | --- | --- |
| Server unit tests pass (13 tests) | VERIFIED | `python test_server.py`: Ran 13 tests, OK |
| Tested with mcp 1.30.0 on Python 3.14 | VERIFIED | version read from the local venv |
| Server exposes exactly three tools | VERIFIED | test `test_exactly_three_tools` |
| Wildcard bind is refused (exit 2) | VERIFIED | ran with `0.0.0.0`; printed an error, exit 2 |
| Server starts on loopback and answers HTTP | VERIFIED | started on 127.0.0.1; an empty POST got HTTP 400 (rejected as invalid MCP) |
| A real MCP client completed a tool call end to end | UNVERIFIED | not run; tests call the tool functions directly |
| Symlink swap race (check then write) is handled | UNVERIFIED | known gap, not tested |
| Lint passes (ruff) in CI | UNVERIFIED | CI has not run; ruff not installed locally. Only `py_compile` was run |
| Works on Windows or macOS | UNVERIFIED | only Linux tried; `O_NOFOLLOW` is POSIX |
| Rules stop an agent misbehaving | UNVERIFIED | not measured |

## Limitations

- Rules reduce risk. They do not guarantee safety. Agents can still ignore them.
- The server has no authentication and the tests do not cover a live client session.
- `write_task` overwrites `TASK.md` without a backup.
- No metrics are claimed. Nothing here was benchmarked.

## License

MIT. See [LICENSE](LICENSE).
