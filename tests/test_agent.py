"""Run the real graph and MCP server with a scripted model in place of the LLM."""

import asyncio

from langchain_core.messages import AIMessage

from chipflow.agent import failing_checks, run_agent
from chipflow.cases import load
from chipflow.llm import Diagnosis
from chipflow.memory import Memory


class ScriptedModel:
    """Investigates once per attempt, then gives the next diagnosis in the script."""

    def __init__(self, *diagnoses):
        self.diagnoses = list(diagnoses)
        self.prompts = []
        self.tool_names = []
        self.answers = []

    def bind_tools(self, tools):
        self.tool_names = [t.name for t in tools]
        return Chat(self)

    def with_structured_output(self, *_args, **_kwargs):
        return Answer(self)


class Chat:
    def __init__(self, model):
        self.model = model

    async def ainvoke(self, messages):
        self.model.prompts.append(messages)
        if messages[-1].type == "human":
            call = {"name": "read_design", "args": {}, "id": f"call{len(messages)}"}
            return AIMessage("", tool_calls=[call])
        return AIMessage("I have enough evidence.")


class Answer(Chat):
    async def ainvoke(self, messages):
        self.model.answers.append(messages[0].content)
        return {"parsed": self.model.diagnoses.pop(0), "raw": AIMessage("")}


def fix(old, new, evidence="cnt <= duty"):
    return Diagnosis(root_cause="compare", evidence=[evidence], old_code=old, new_code=new)


GOOD = fix("cnt <= duty", "cnt < duty")
BAD = fix("cnt <= duty", "cnt == duty", evidence="something invented")


def run(model, memory=None):
    return asyncio.run(run_agent(load("pwm"), model, memory))


def test_wrong_fix_triggers_reflection_then_success():
    model = ScriptedModel(BAD, GOOD)
    got = run(model)
    assert got["verified"] and got["attempts"] == 2
    feedback = [m.content for m in got["messages"] if "did not work" in str(m.content)]
    assert len(feedback) == 1 and "something invented" in feedback[0]


def test_gives_up_after_three_attempts():
    got = run(ScriptedModel(BAD, BAD, BAD))
    assert not got["verified"] and got["attempts"] == 3


def test_model_cannot_call_the_verifier_directly():
    model = ScriptedModel(GOOD)
    run(model)
    assert "read_design" in model.tool_names and "test_fix" not in model.tool_names


def test_verified_fix_is_recalled_next_session(tmp_path):
    path = tmp_path / "memory.db"
    assert run(ScriptedModel(GOOD), Memory(path))["recalled"] == 0
    model = ScriptedModel(GOOD)
    assert run(model, Memory(path))["recalled"] == 1
    assert "cnt < duty" in model.prompts[0][1].content  # while investigating
    assert "cnt < duty" in model.answers[0]  # and when writing the diagnosis


def test_editing_the_testbench_is_refused_with_a_hint():
    wrong_file = fix("high = high + out;", "high = high + 1;")
    got = run(ScriptedModel(wrong_file, GOOD))
    assert got["verified"]
    assert any("testbench, which is correct" in str(m.content) for m in got["messages"])


def test_retry_is_told_what_failed_and_sees_the_original_code():
    model = ScriptedModel(BAD, GOOD)
    run(model)
    retry = model.answers[1]
    assert "cnt == duty" in retry.split("# Fixes that already failed")[1]
    assert "assign out = (cnt <= duty);" in retry.split("# Simulation log")[0]


def test_failing_checks_are_read_from_the_log():
    log = "FAIL t=180 ns high_cycles: expected 0 (0x0), got 1 (0x1)\nRESULT: FAIL (1 mismatches)"
    assert failing_checks(log) == "high_cycles"
