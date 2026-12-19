"""The comparison points: the same model given everything in one prompt, without tools.

run_baseline answers once. run_retry may answer up to three times, keeping the first answer the
simulator accepts. Beating run_retry means the agent gains from more than extra attempts.
"""

import time

from .cases import Case
from .llm import Diagnosis, for_attempt, get_model, tokens
from .sim import PatchError, apply_patch, simulate

PROMPT = """You are a hardware verification engineer. A Verilog design fails its testbench.
Find the single bug in the design. The testbench and specification are correct.
Fix only that bug, with the smallest possible change. Copy old_code exactly from the design and
include enough of the line for it to be unique.

# Specification
{spec}

# Design
{design}

# Testbench
{testbench}

# Simulation log
{log}
"""


async def run_baseline(case: Case, model=None, attempts: int = 1) -> dict:
    """Give the model everything up front, then test its answer."""
    design, testbench = case.read("design.v"), case.read("tb.v")
    model = model or get_model()
    began, used = time.perf_counter(), 0
    prompt = PROMPT.format(
        spec=case.read("spec.md"),
        design=design,
        testbench=testbench,
        log=simulate(design, testbench).log,
    )
    for attempt in range(1, attempts + 1):
        answer = for_attempt(model, attempt).with_structured_output(
            Diagnosis, method="json_schema", include_raw=True
        )
        out = await answer.ainvoke(prompt)
        used += tokens(out["raw"])
        found, verified, result = out["parsed"], False, "The diagnosis was not valid JSON."
        if found:
            try:
                checked = simulate(apply_patch(design, found.old_code, found.new_code), testbench)
                verified, result = checked.passed, checked.log
            except PatchError as error:
                result = f"PATCH ERROR: {error}"
        if verified:
            break
    return {
        "diagnosis": found, "verified": verified, "result": result, "attempts": attempt,
        "tool_calls": 0, "tokens": used, "seconds": time.perf_counter() - began,
    }  # fmt: skip


async def run_retry(case: Case, model=None) -> dict:
    return await run_baseline(case, model, attempts=3)
