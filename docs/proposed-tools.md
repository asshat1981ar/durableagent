# Proposed Tools

## todo-cli

```bash
python -m durableagent.tools.todo list --status pending
python -m durableagent.tools.todo add "Refactor login"
python -m durableagent.tools.todo done 3
```

## plan-cli

```bash
python -m durableagent.tools.plan load .hermes/plans/2026-07-12_145500-durableagent.md
```

## reflect-cli

```bash
python -m durableagent.tools.reflect list --trigger terminal
python -m durableagent.tools.reflect search "timeout"
```

## gap-cli

```bash
python -m durableagent.tools.gap analyze "deploy Android app to Google Play"
```

## agent-cli

```bash
python -m durableagent.tools.agent spawn "Review PR for audio integration" --agent review-agent
```

## hermes-bridge

See `scripts/hermes_bridge.py`. Polls `.durableagent/requests/` and writes results to `.durableagent/results/`.
