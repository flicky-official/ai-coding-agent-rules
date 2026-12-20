# TASK (worked example, fake project "todo-api")

## Goal
Finish todo-api so items can be created, listed and deleted.

## Milestones
1. Project skeleton with one passing test.
2. `POST /items` and `GET /items` with tests.
3. `DELETE /items/{id}`: 204 on success, 404 if missing, with tests.
4. Short README with run and test commands.

## Acceptance checks
- `pytest -q` passes after each milestone.
- Each milestone is one local commit.

## Constraints
- Standard library plus the web framework already in use.
- Do not push. Do not install new dependencies without asking.

## Out of scope
- Authentication.
- Persistent storage.
