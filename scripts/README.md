# Hermes Bridge

`scripts/hermes_bridge.py` is a polling bridge between DurableAgent and the Hermes runtime.

DurableAgent emits JSON tool requests to `.durableagent/requests/`. The bridge
reads them, executes equivalent operations (file reads, writes, shell commands),
and writes results to `.durableagent/results/`.

This is needed because a standalone Python process cannot call Hermes tools
directly. In a future version the bridge may be replaced by running DurableAgent
itself as a Hermes subagent.

## Run

```bash
python durableagent/scripts/hermes_bridge.py
```

## Supported requests

- `read_file` — read text file
- `write_file` — write text file
- `terminal` — run shell command
- `search_files` — stub (requires Hermes for real search)
