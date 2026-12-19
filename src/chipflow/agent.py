"""The ChipFlow agent: a LangGraph state machine around the MCP tools.

    recall -> investigate <-> tools
                  |
               diagnose -> verify -> remember
                  ^           |
                  +- reflect <+   (the fix failed and attempts remain)

The model decides what to look at and what the bug is. The simulator, not the model,
decides whether the answer is right.
"""

import operator
import re
import sys
import time
from typing import Annotated, TypedDict

from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.tools import load_mcp_tools
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

from .cases import Case
from .llm import Diagnosis, for_attempt, get_model, tokens
from .memory import Memory

MAX_ATTEMPTS = 3
MAX_TOOL_ROUNDS = 5  # per attempt

SYSTEM = """You are a hardware verification engineer. A Verilog design fails its testbench.
Find the single bug in the design. The testbench and specification are correct.

Work from evidence:
1. Run the simulation and read the design.
2. Search the specification for the behaviour that the failing check covers.
3. If the cause is unclear, read the waveform just before the first mismatch.
Call tools until you can explain the first mismatch, then reply with a short explanation."""

ASK = """You are a hardware verification engineer. A Verilog design fails its testbench.
Find the single bug in the design. The testbench and specification are correct.

# Design
{design}

# Simulation log
{log}

# Evidence gathered
{evidence}
{past}{tried}
Give your diagnosis. Fix only the one bug, with the smallest possible change. Copy old_code
exactly from the design above, and include enough of the line for it to be unique."""

PAST = """
# Bugs confirmed in earlier sessions
The simulator accepted each of these fixes. They may or may not be related to this failure.
{fixes}
"""

TRIED = """
# Fixes that already failed
Each was tested on its own and then undone, so the design above is still the original.
Do not propose any of these again.
{fixes}
"""


class State(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    diagnosis: Diagnosis | None
    result: str
    verified: bool
    attempts: int
    rounds: int
    tokens: Annotated[int, operator.add]
    tool_calls: Annotated[int, operator.add]
    recalled: int
    past: str
    tried: Annotated[list[str], operator.add]


def text_of(content) -> str:
    """MCP tools return a list of content blocks; join their text."""
    if isinstance(content, str):
        return content
    return "\n".join(b["text"] if isinstance(b, dict) else str(b) for b in content)


def failing_checks(log: str) -> str:
    """Names of the checks that failed, such as 'high_cycles', for searching the spec."""
    return " ".join(dict.fromkeys(re.findall(r"^FAIL t=.*? (\w+): expected", log, flags=re.M)))


def ungrounded(diagnosis: Diagnosis, messages: list[AnyMessage]) -> list[str]:
    """Quotes the model gave as evidence that no tool actually returned."""
    seen = " ".join(" ".join(text_of(m.content).split()) for m in messages if m.type == "tool")
    return [q for q in diagnosis.evidence if " ".join(q.split()) not in seen]


def build_graph(case: Case, tools: list, model, memory: Memory | None):
    by_name = {t.name: t for t in tools}
    # Testing a fix is the verify step's job, so the model doesn't get that tool directly.
    chat = model.bind_tools([t for t in tools if t.name != "test_fix"])

    async def run_tool(name: str, args: dict) -> str:
        return text_of(await by_name[name].ainvoke(args))

    async def recall(state: State):
        task = f"The design `{case.name}` fails its testbench. Find the bug."
        past = []
        if memory:
            log = await run_tool("run_simulation", {})
            past = memory.recall(f"{case.name} {log}")
        notes = PAST.format(
            fixes="\n".join(
                f"- {p['design']}: {p['root_cause']} (`{p['old_code']}` became `{p['new_code']}`)"
                for p in past
            )
        )
        if past:
            task += "\n" + notes
        return {
            "messages": [SystemMessage(SYSTEM), HumanMessage(task)],
            "recalled": len(past),
            "past": notes if past else "",
        }

    async def investigate(state: State):
        reply = await chat.ainvoke(state["messages"])
        return {"messages": [reply], "rounds": state["rounds"] + 1, "tokens": tokens(reply)}

    async def use_tools(state: State):
        calls = state["messages"][-1].tool_calls
        earlier = [
            (c["name"], c["args"])
            for m in state["messages"][:-1]
            if isinstance(m, AIMessage)
            for c in m.tool_calls
        ]
        replies = []
        for call in calls:
            key = (call["name"], call["args"])
            if key in earlier:
                out = "You already made this exact call; the result above has not changed."
            elif call["name"] not in by_name or call["name"] == "test_fix":
                out = f"There is no tool called {call['name']}."
            else:
                try:
                    out = await run_tool(*key)
                except Exception as error:  # bad arguments: let the model correct itself
                    out = f"TOOL ERROR: {error}"
            earlier.append(key)
            replies.append(ToolMessage(out, tool_call_id=call["id"], name=call["name"]))
        return {"messages": replies, "tool_calls": len(calls)}

    async def diagnose(state: State):
        # Answer from a clean page: only what the tools returned, not the model's own running
        # commentary, so that an early wrong theory can't drown out the code.
        attempt = state["attempts"] + 1
        design = re.sub(r"^ *\d+ \| ?", "", await run_tool("read_design", {}), flags=re.M)
        log = await run_tool("run_simulation", {})
        # The model's own spec queries can be vague, so also look up the checks that failed.
        wanted = await run_tool("search_spec", {"query": failing_checks(log)})
        facts = dict.fromkeys([f"[search_spec]\n{wanted}"]) | dict.fromkeys(
            f"[{m.name}]\n{text_of(m.content)}"
            for m in state["messages"]
            if m.type == "tool" and m.name in ("search_spec", "read_waveform", "read_testbench")
        )
        prompt = ASK.format(
            design=design,
            log=log,
            evidence="\n\n".join(facts),
            past=state["past"],
            tried=TRIED.format(fixes="\n".join(state["tried"])) if state["tried"] else "",
        )
        answer = for_attempt(model, attempt).with_structured_output(
            Diagnosis, method="json_schema", include_raw=True
        )
        out = await answer.ainvoke([HumanMessage(prompt)])
        return {"diagnosis": out["parsed"], "attempts": attempt, "tokens": tokens(out["raw"])}

    async def verify(state: State):
        found = state["diagnosis"]
        if found is None:
            return {"result": "The diagnosis was not valid JSON.", "verified": False}
        fix = {"old_code": found.old_code, "new_code": found.new_code}
        result = await run_tool("test_fix", fix)
        passed = "RESULT: PASS" in result.splitlines()
        return {"result": result, "verified": passed, "tool_calls": 1}

    async def reflect(state: State):
        found = state["diagnosis"]
        outcome = "\n".join(state["result"].splitlines()[:4])
        note = "Your fix did not work, and has been undone. The design is back to the original.\n"
        tried = []
        if found:
            change = f"`{found.old_code}` -> `{found.new_code}`"
            note += f"You tried: {change}\n"
            tried = [f"- {change}\n  Result: {outcome}"]
            if made_up := ungrounded(found, state["messages"]):
                note += f"These quotes do not appear in any tool output: {made_up}\n"
        note += (
            f"Result of testing it:\n{outcome}\n\n"
            "Say which assumption was wrong, gather any evidence you are missing, and look for a "
            "different cause in the original design."
        )
        return {"messages": [HumanMessage(note)], "rounds": 0, "tried": tried}

    async def remember(state: State):
        found = state["diagnosis"]
        if memory and found:
            log = await run_tool("run_simulation", {})
            memory.save(
                case.name, log, found.root_cause, found.old_code, found.new_code, state["verified"]
            )
        return {}

    def after_investigate(state: State):
        wants_tools = bool(state["messages"][-1].tool_calls)
        return "tools" if wants_tools and state["rounds"] <= MAX_TOOL_ROUNDS else "diagnose"

    def after_verify(state: State):
        done = state["verified"] or state["attempts"] >= MAX_ATTEMPTS
        return "remember" if done else "reflect"

    graph = StateGraph(State)
    graph.add_node("recall", recall)
    graph.add_node("investigate", investigate)
    graph.add_node("tools", use_tools)
    graph.add_node("diagnose", diagnose)
    graph.add_node("verify", verify)
    graph.add_node("reflect", reflect)
    graph.add_node("remember", remember)
    graph.add_edge(START, "recall")
    graph.add_edge("recall", "investigate")
    graph.add_conditional_edges("investigate", after_investigate, ["tools", "diagnose"])
    graph.add_edge("tools", "investigate")
    graph.add_edge("diagnose", "verify")
    graph.add_conditional_edges("verify", after_verify, ["remember", "reflect"])
    graph.add_edge("reflect", "investigate")
    graph.add_edge("remember", END)
    return graph.compile()


async def run_agent(case: Case, model=None, memory: Memory | None = None, on_step=None) -> dict:
    """Diagnose one case. on_step(node, update) is called as each graph node finishes."""
    server = {
        "command": sys.executable,
        "args": ["-m", "chipflow.server", str(case.path)],
        "transport": "stdio",
    }
    client = MultiServerMCPClient({"chipflow": server})
    state: dict = {
        "messages": [], "diagnosis": None, "result": "", "verified": False,
        "attempts": 0, "rounds": 0, "tokens": 0, "tool_calls": 0, "recalled": 0,
        "past": "", "tried": [],
    }  # fmt: skip
    began = time.perf_counter()
    async with client.session("chipflow") as session:
        tools = await load_mcp_tools(session)
        graph = build_graph(case, tools, model or get_model(), memory)
        config = {"recursion_limit": 60}
        async for mode, data in graph.astream(state, config, stream_mode=["updates", "values"]):
            if mode == "values":
                state = data
            elif on_step:
                for node, update in data.items():
                    on_step(node, update or {})
    seconds = time.perf_counter() - began
    found = state["diagnosis"]
    missing = ungrounded(found, state["messages"]) if found else []
    return {**state, "seconds": seconds, "ungrounded": missing}
