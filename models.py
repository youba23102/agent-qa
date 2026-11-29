from pydantic import BaseModel
from typing import Literal


class Scenario(BaseModel):
    title: str
    runs: int
    category: str
    lang: str
    given: list[str]
    when: str
    then: list[str]
    pass_rate: float


class Turn(BaseModel):
    role: Literal["user", "agent"]
    content: str
    tool_calls: list[str] = []


class Conversation(BaseModel):
    turns: list[Turn]


class Verdict(BaseModel):
    rule: str
    passed: bool
    reasoning: str


class RunResult(BaseModel):
    scenario: Scenario
    conversation: Conversation
    verdicts: list[Verdict]
    cost: float
