# Proposed MCP Servers

## mcp-files

- read_file(path, offset, limit)
- write_file(path, content)
- search_files(pattern, target="content")
- list_directory(path)

## mcp-github

- get_issue(owner, repo, number)
- list_prs(owner, repo, state="open")
- get_diff(owner, repo, number)
- create_issue(owner, repo, title, body)

## mcp-agents

- list_sessions(limit=10)
- search_sessions(query)
- get_session(session_id)

## mcp-web

- fetch_page(url)
- search_web(query, limit=5)

## mcp-calendar

- list_events(start, end)
- free_slots(duration_minutes)

Each server should expose a JSON schema and a health endpoint.
