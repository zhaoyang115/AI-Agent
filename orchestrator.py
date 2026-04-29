from app.agents.base import AgentState
from app.services.retrieval_service import RetrievalService


class RetrievalAgent:
    def __init__(self) -> None:
        self.retrieval = RetrievalService()

    def run(self, state: AgentState) -> AgentState:
        state.retrieved = self.retrieval.search(state.question, state.user)
        state.trace.append(f"RetrievalAgent: retrieved={len(state.retrieved)}")
        return state
