# Workflow

One loop, repeated. Each pass is one small milestone and one local commit.

![architecture](architecture.svg)

1. **Plan.** You and the agent agree the goal and split it into small, testable milestones.
2. **TASK.md.** The plan is written to `TASK.md` (by hand, or with the `write_task` tool). It is your instruction and the agent must not edit it.
3. **Agent does one milestone.** It reads `HANDOFF.md`, does the first milestone not listed under Done, runs the checks, and stops.
4. **Commit.** One local commit per milestone. Never pushed by the agent.
5. **HANDOFF.md.** The agent records what is VERIFIED, what is broken, and the one exact next step.
6. **Review.** You run a review. If `REVIEW.md` exists, the agent fixes only its top 3 items and shows the diff first.

Then go back to step 3 with the next milestone.

## Failure paths

- Same error twice: the agent stops and reports what it tried.
- 15 tool calls with no verified result: stop and report.
- An action on the ask-first list: the agent asks one question and waits.
- HANDOFF.md missing, unclear, or contradicting git: the agent asks one question.

## Why a file handoff

Chats get long and are lost. A short file in the repo survives, can be reviewed, and can be pasted (the PASTE BLOCK) into a fresh session.

## Limits

Rules reduce risk but do not guarantee safety. An agent can still ignore them. Review the diffs.
