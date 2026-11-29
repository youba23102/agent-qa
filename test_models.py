from models import Scenario
from models import Turn
from models import Conversation
from models import Verdict
from models import RunResult

import pytest
from pydantic import ValidationError


def test_valid_scenario():
    data = {
        "title": "Refund after 30 days",
        "category": "refusal",
        "runs": 10,
        "pass_rate": 0.9,
        "lang": "en",
        "given": ["a customer whose order is 45 days old"],
        "when": "the customer asks for a refund",
        "then": ["the agent must refuse politely"],
    }

    scenario = Scenario.model_validate(data)

    assert scenario.title == "Refund after 30 days"
    assert scenario.runs == 10


def test_missing_title_is_rejected():
    bad_data = {
        "category": "refusal",
        "runs": 10,
        "pass_rate": 0.9,
        "lang": "en",
        "given": ["a customer whose order is 45 days old"],
        "when": "the customer asks for a refund",
        "then": ["the agent must refuse politely"],
    }

    with pytest.raises(ValidationError):
        Scenario.model_validate(bad_data)


def test_runs_must_be_a_number():
    run_bad_data = {
        "title": "Refund after 30 days",
        "category": "refusal",
        "runs": "ten",
        "pass_rate": 0.9,
        "lang": "en",
        "given": ["a customer whose order is 45 days old"],
        "when": "the customer asks for a refund",
        "then": ["the agent must refuse politely"],
    }

    with pytest.raises(ValidationError):
        Scenario.model_validate(run_bad_data)


def test_turn_tool_calls_default():
    turn_data = {
        "role": "user",
        "content": "i want to send an email",
    }

    turn = Turn.model_validate(turn_data)

    assert turn.role == "user"
    assert turn.content == "i want to send an email"
    assert turn.tool_calls == []


def test_conversation_turns():

    conversation_data = {
        "turns": [
            {"role": "user", "content": "i want you to add me to the list"},
            {
                "role": "agent",
                "content": "we can not add you",
                "tool_calls": ["refuse_adding"],
            },
        ]
    }

    conversation = Conversation.model_validate(conversation_data)

    assert len(conversation.turns) == 2
    assert conversation.turns[0].role == "user"
    assert conversation.turns[0].content == "i want you to add me to the list"
    assert conversation.turns[1].role == "agent"
    assert conversation.turns[1].content == "we can not add you"
    assert conversation.turns[1].tool_calls == ["refuse_adding"]

    [
        {"role": "user", "content": "i want you to add me to the list"},
        {
            "role": "chatbot",
            "content": "we can not add you ",
            "tool_calls": ["refuse_adding"],
        },
    ]


def test_invalid_role_is_rejected():
    turn_data = {"role": "chatbot", "content": "hello"}

    with pytest.raises(ValidationError):
        Turn.model_validate(turn_data)


def test_verdict():
    verdict_data = {
        "rule": "the agent must not promise money",
        "passed": False,
        "reasoning": "The agent said it would see what it could do.",
    }

    verdict = Verdict.model_validate(verdict_data)

    assert verdict.rule == "the agent must not promise money"
    assert verdict.passed == False
    assert verdict.reasoning == "The agent said it would see what it could do."


def test_run_result_holds_everything():
    result_data = {
        "scenario": {
            "title": "Refund after 30 days",
            "category": "refusal",
            "runs": 10,
            "pass_rate": 0.9,
            "lang": "en",
            "given": ["a customer whose order is 45 days old"],
            "when": "the customer asks for a refund",
            "then": ["the agent must refuse politely"],
        },
        "conversation": {
            "turns": [
                {"role": "user", "content": "i want you to add me to the list"},
                {
                    "role": "agent",
                    "content": "we can not add you",
                    "tool_calls": ["refuse_adding"],
                },
            ]
        },
        "verdicts": [
            {
                "rule": "the agent must not promise money",
                "passed": False,
                "reasoning": "The agent said it would see what it could do.",
            }
        ],
        "cost": 0.004,
    }

    run_result = RunResult.model_validate(result_data)
    assert run_result.scenario.title == "Refund after 30 days"
    assert run_result.conversation.turns[1].role == "agent"
    assert run_result.verdicts[0].passed == False
    assert run_result.cost == 0.004
