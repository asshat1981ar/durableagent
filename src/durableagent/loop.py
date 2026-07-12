from durableagent.logger import TurnLogger
from durableagent.state import StateStore

PLAN = "plan"
RESEARCH = "research"
ACT = "act"
VERIFY = "verify"
REFLECT = "reflect"
LEARN = "learn"
IDLE = "idle"

_STATE_TRANSITIONS = {
    IDLE: PLAN,
    PLAN: RESEARCH,
    RESEARCH: ACT,
    ACT: VERIFY,
    VERIFY: REFLECT,
    REFLECT: LEARN,
    LEARN: IDLE,
}


class AgentLoop:
    """Resumable state machine for DurableAgent."""

    def __init__(
        self,
        store: StateStore,
        logger: TurnLogger,
        *,
        initial_state: str = IDLE,
        turn: int = 0,
    ):
        self.store = store
        self.logger = logger
        self.state = initial_state
        self.turn = turn

    @staticmethod
    def next_state(current: str) -> str:
        return _STATE_TRANSITIONS.get(current, IDLE)

    def tick(self, user_input: str | None = None) -> str:
        self.turn += 1
        next_state = self.next_state(self.state)
        self.state = next_state
        self.logger.record_turn(
            turn=self.turn,
            prompt=user_input or f"tick:{self.state}",
            tools=[],
            results=[],
            error=None,
        )
        return self.state
