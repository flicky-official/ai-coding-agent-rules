# HANDOFF

## PASTE BLOCK
Goal: public repo with agent safety rules, a handoff loop, and a small MCP tool server.
Works: rules, templates, examples, server, docs, README, license and CI file are written and committed locally.
Works: the 13 server tests pass; wildcard bind is refused; the server starts on loopback.
Next: run CI on a host (not done), and test with a real MCP client (not done).
Broken: nothing known. Ruff has not been run.
Nothing has been pushed.
No remote is configured.

## Goal
Portfolio repo "ai-coding-agent-rules".

## Done (VERIFIED only)
- Rules, templates, examples, docs, README, LICENSE, CI file written and committed (9 commits).
- Server tests: 13 passed (mcp 1.30.0, Python 3.14).
- Wildcard bind refused, exit 2.
- Server started on loopback; empty POST returned HTTP 400.
- Self-check grep: no banned names, no real paths, no emails, no tokens.

## In progress
- Nothing.

## Broken or unknown
- UNVERIFIED: ruff lint (not installed locally), CI run, real MCP client session, symlink swap race.

## Decisions and failed approaches
- Server has no authentication; loopback only by default.
- Editor limit forced server.py to be written in two parts.

## Git state
- 9 local commits, clean tree. Never pushed.

## How to run tests
`cd mcp-handoff; ../.venv/bin/python test_server.py`

## Exact next step
Run a real MCP client against the server (list_projects, read_handoff, write_task) and record the result.

## Do not touch
- `.venv/`
