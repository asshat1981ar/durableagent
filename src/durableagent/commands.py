from durableagent.state import StateStore


class CommandHandler:
    """Parses slash commands and stores them durably."""

    def __init__(self, store: StateStore):
        self.store = store

    def handle(self, text: str) -> dict:
        stripped = text.strip()
        if stripped.startswith("/plan"):
            return self._store_plan(stripped)
        if stripped.startswith("/research"):
            return self._store_research(stripped)
        if stripped.startswith("/todo"):
            return self._store_todo(stripped)
        if stripped.startswith("/fixme"):
            return self._store_fixme(stripped)
        if stripped.startswith("/goal"):
            return self._store_goal(stripped)
        return {"type": "chat", "content": stripped}

    def _extract_body(self, text: str, prefix: str) -> str:
        return text[len(prefix):].strip()

    def _store_plan(self, text: str) -> dict:
        body = self._extract_body(text, "/plan")
        title = body.split("\n", 1)[0][:120]
        plan_id = self.store.create_plan(title=title, body=body, source="user")
        return {"type": "plan", "id": plan_id, "title": title}

    def _store_research(self, text: str) -> dict:
        body = self._extract_body(text, "/research")
        plan_id = self.store.create_plan(
            title=f"Research: {body[:100]}", body=body, source="research"
        )
        return {"type": "research", "id": plan_id, "title": f"Research: {body[:100]}"}

    def _store_todo(self, text: str) -> dict:
        content = self._extract_body(text, "/todo")
        todo_id = self.store.create_todo(content)
        return {"type": "todo", "id": todo_id, "content": content}

    def _store_fixme(self, text: str) -> dict:
        content = self._extract_body(text, "/fixme")
        fixme_id = self.store.create_fixme(content, source="user")
        return {"type": "fixme", "id": fixme_id, "content": content}

    def _store_goal(self, text: str) -> dict:
        body = self._extract_body(text, "/goal")
        title = body.split("\n", 1)[0][:120]
        goal_id = self.store.create_goal(title=title, body=body)
        return {"type": "goal", "id": goal_id, "title": title}
