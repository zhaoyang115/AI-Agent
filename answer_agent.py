from dataclasses import dataclass, field
from typing import Any


@dataclass
class AgentState:
    question: str
    user: dict
    intent: str = "unknown"
    retrieved: list[dict] = field(default_factory=list)
    answer: str = ""
    execution: dict | None = None
    trace: list[str] = field(default_factory=list)
    extra: dict[str, Any] = field(default_factory=dict)
