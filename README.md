# DurableAgent

A self-directed agent runtime with durable state, error recovery, skill integration, and autonomous learning.

## Quick start

```bash
cd durableagent
PYTHONPATH=src:.deps python3 -m pytest
PYTHONPATH=src:.deps python3 -m durableagent human-repl
```

## Interactive modes

- `human-repl` — **recommended** human-in-the-loop mode. Read-only actions run automatically; writes, shell commands, subagents, cron jobs, and deployments pause for approval. A specialized agent is proposed for each phase.
- `repl` — legacy fully-autonomous loop.
- `tick` — single autonomous background tick.

## Slash commands (in `human-repl` and `repl`)

- `/plan TITLE\nBODY` — store a plan
- `/todo CONTENT` — add a todo
- `/fixme CONTENT` — record a fixme
- `/goal TITLE\nBODY` — set a goal
- `/research TOPIC` — start research session
- `/tick` — advance the loop and show the proposed specialized agent
- `/next` — show next self-prompt
- `/quit` — exit REPL

## Human-in-the-loop behavior

The runtime classifies every proposed tool call as low/medium/high risk:

- **Low risk** (read-only): `read_file`, `search_files`, `session_search`, `skills_list`, `skill_view` — runs automatically.
- **Medium risk** (observational shell commands): `terminal` with `ls`, `grep`, etc. — prompts for approval.
- **High risk** (mutating or external): `write_file`, `patch`, `terminal` with install/deploy/dangerous commands, `delegate_task`, `cronjob`, `execute_code` — always prompts.

When a risky action is proposed, the gate shows the tool, arguments, reason, and the specialized agent that would execute it. The human approves (`y`), rejects (`n`), or edits (`e`).

## Specialized agents

The default registry includes:

- `research-agent` — gather context, read files, search history
- `code-agent` — implement with TDD, prefer patch over write_file
- `test-agent` — write and run tests, verify edge cases
- `review-agent` — review code/style/security with line references
- `deploy-agent` — prepare and execute deployments; always asks before production changes

The loop selects an agent based on the current state (`plan`, `research`, `act`, `verify`, etc.) and task hint.

## Tests

```bash
cd durableagent
PYTHONPATH=src:.deps python3 -m pytest
```

## Notes

- No git repository exists in the workspace yet; changes are tracked in `DEVELOPMENT_LOG.md`.
- `pytest` is installed to a local `.deps/` directory because virtualenv creation is blocked on this Termux/PRoot setup.
