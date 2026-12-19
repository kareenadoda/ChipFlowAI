"""Benchmark the agent against the same model without tools."""

import json
import platform
from datetime import UTC, datetime
from pathlib import Path
from statistics import mean, median

from .agent import run_agent
from .baseline import run_baseline, run_retry
from .cases import Case
from .llm import get_model

SYSTEMS = {
    "baseline": ("Single prompt", run_baseline),
    "retry": ("Single prompt, 3 tries", run_retry),
    "agent": ("ChipFlow agent", run_agent),
}
FIELDS = ("verified", "attempts", "tool_calls", "tokens", "seconds")


async def run_bench(cases: list[Case], out: Path, model_name: str | None = None) -> dict:
    model = get_model(model_name)
    await model.ainvoke("Reply with OK.")  # load the model first so no run pays for it
    rows = []
    for case in cases:
        # No memory here: remembering a case's answer would make a repeat run meaningless.
        for system, (_, run) in SYSTEMS.items():
            row = {"case": case.name, "bug_class": case.truth["bug_class"], "system": system}
            try:
                got = await run(case, model)
                row |= {k: got[k] for k in FIELDS}
                row["diagnosis"] = got["diagnosis"].model_dump() if got["diagnosis"] else None
                row["result"] = got["result"]
            except Exception as error:  # count a crash as a failure rather than hiding it
                row |= {k: 0 for k in FIELDS} | {"verified": False, "error": repr(error)}
            rows.append(row)
            mark = "PASS" if row["verified"] else "fail"
            print(
                f"{case.name:18} {system:9} {mark}  {row['seconds']:6.1f}s  "
                f"{row['tokens']:6} tokens  {row['tool_calls']} tool calls  "
                f"{row['attempts']} attempt(s)",
                flush=True,
            )
    report = {
        "date": datetime.now(UTC).strftime("%Y-%m-%d"),
        "model": model.model,
        "machine": f"{platform.system()} {platform.machine()}",
        "summary": {s: summarize([r for r in rows if r["system"] == s]) for s in SYSTEMS},
        "rows": rows,
    }  # fmt: skip
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")
    print("\n" + markdown(report) + f"\nSaved {out}")
    return report


def summarize(rows: list[dict]) -> dict:
    return {
        "solved": sum(r["verified"] for r in rows),
        "solved_first_try": sum(r["verified"] and r["attempts"] == 1 for r in rows),
        "cases": len(rows),
        "median_seconds": round(median(r["seconds"] for r in rows), 1),
        "mean_tokens": round(mean(r["tokens"] for r in rows)),
        "mean_tool_calls": round(mean(r["tool_calls"] for r in rows), 1),
    }


def markdown(report: dict) -> str:
    results = report["summary"]
    total = f" / {results['agent']['cases']}"
    lines = [
        "| | " + " | ".join(SYSTEMS[s][0] for s in results) + " |",
        "|---" * (len(results) + 1) + "|",
    ]
    for label, key, tail in (
        ("Bugs fixed", "solved", total),
        ("Fixed on the first attempt", "solved_first_try", total),
        ("Median time per case", "median_seconds", " s"),
        ("Mean tokens per case", "mean_tokens", ""),
        ("Mean tool calls per case", "mean_tool_calls", ""),
    ):
        lines.append(
            f"| {label} | " + " | ".join(f"{r[key]:,}{tail}" for r in results.values()) + " |"
        )
    return "\n".join(lines) + "\n"
