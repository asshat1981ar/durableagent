from durableagent.state import StateStore


class SelfPrompter:
    """Generate next-step prompts from durable backlog."""

    def __init__(self, store: StateStore):
        self.store = store

    def next_prompt(self) -> dict:
        todos = self.store.list_todos(status="pending")
        if todos:
            top = todos[0]
            return {
                "role": "self",
                "content": (
                    f"Next todo: {top['content']} (id={top['id']}). "
                    "Start with /research then /plan."
                ),
                "item_id": top["id"],
                "item_type": "todo",
            }
        fixmes = self.store.list_fixmes(status="open")
        if fixmes:
            top = fixmes[0]
            return {
                "role": "self",
                "content": f"Next fixme: {top['content']} (id={top['id']}).",
                "item_id": top["id"],
                "item_type": "fixme",
            }
        goals = self.store.list_goals(status="active")
        if goals:
            top = goals[0]
            return {
                "role": "self",
                "content": f"Active goal: {top['title']}. Decompose into todos.",
                "item_id": top["id"],
                "item_type": "goal",
            }
        return {
            "role": "system",
            "content": "No pending work. Awaiting user input.",
        }
