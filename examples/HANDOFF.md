# HANDOFF (worked example, fake project "todo-api")

## PASTE BLOCK
Goal: a small to-do list web API with create, list and delete.
Works: create and list endpoints return the right data in tests.
Next: add the delete endpoint.
Broken: nothing known.
Tests: 4 passing in the last run.
Style: plain Python, no extra libraries.
Rule: commit locally only, never push.
Rule: do not touch the data folder.
Open question: none.
Last commit: add list endpoint.
Milestone 3 of 4 is next.
Review: not yet run.

## Goal
Build todo-api: create, list and delete to-do items, stored in memory.

## Done (VERIFIED only)
- Milestone 1: project skeleton. VERIFIED: `pytest` ran, 1 passed.
- Milestone 2: create and list endpoints. VERIFIED: `pytest` ran, 4 passed.

## In progress
- Nothing.

## Broken or unknown
- UNKNOWN: behaviour with more than 1000 items (not tested).

## Decisions and failed approaches
- In-memory storage chosen for simplicity. Tradeoff: data is lost on restart.
- Tried a global counter for ids; replaced by uuid4 because tests interfered with each other.

## Git state
- Clean working tree.
- Last commit: "add list endpoint".

## How to run tests
`pytest -q`

## Exact next step
Milestone 3: add `DELETE /items/{id}` returning 204, with a test for a missing id returning 404.

## Do not touch
- `data/` folder
- `.github/`
