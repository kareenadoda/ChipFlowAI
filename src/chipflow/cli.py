"""Command line: chipflow list | run <case> | bench | memory"""

import argparse
import asyncio
import sys
from pathlib import Path

from .agent import run_agent
from .bench import run_bench
from .cases import all_cases, load
from .llm import get_model
from .memory import Memory

MEMORY_PATH = Path.home() / ".chipflow" / "memory.db"


def show_step(node: str, update: dict) -> None:
    if node == "recall":
        print(f"[recall]      {update['recalled']} similar past bug(s) in memory")
    elif node == "investigate":
        message = update["messages"][-1]
        for call in message.tool_calls:
            args = ", ".join(f"{k}={v!r}" for k, v in call["args"].items())
            print(f"[investigate] {call['name']}({args})")
        if message.content and not message.tool_calls:
            print(f"[investigate] {message.content.strip()}")
    elif node == "diagnose" and update["diagnosis"]:
        found = update["diagnosis"]
        print(f"[diagnose]    {found.root_cause}")
        print(f"              - {found.old_code}\n              + {found.new_code}")
    elif node == "verify":
        print(f"[verify]      {update['result'].strip().splitlines()[-1]}")
    elif node == "reflect":
        print("[reflect]     the fix failed, looking again")


async def run_one(args) -> int:
    memory = None if args.no_memory else Memory(args.memory)
    got = await run_agent(load(args.case), get_model(args.model), memory, show_step)
    print(
        f"\n{'FIXED' if got['verified'] else 'NOT FIXED'} in {got['attempts']} attempt(s), "
        f"{got['seconds']:.0f}s, {got['tokens']} tokens, {got['tool_calls']} tool calls"
    )
    if got["ungrounded"]:
        print(f"Warning: quotes not found in any tool output: {got['ungrounded']}")
    return 0 if got["verified"] else 1


def main() -> None:
    parser = argparse.ArgumentParser(prog="chipflow", description=__doc__)
    parser.add_argument("--model", help="Ollama model (default: $CHIPFLOW_MODEL or qwen3:8b)")
    parser.add_argument("--memory", type=Path, default=MEMORY_PATH, help="memory database file")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="list the bundled failing designs")
    run = commands.add_parser("run", help="diagnose one case")
    run.add_argument("case", help="a bundled case, or a folder with design.v, tb.v and spec.md")
    run.add_argument("--no-memory", action="store_true")
    bench = commands.add_parser("bench", help="compare the agent with a single prompt")
    bench.add_argument("cases", nargs="*", help="only these cases")
    bench.add_argument("--split", choices=["dev", "heldout"], default="dev")
    bench.add_argument("--out", type=Path, help="default: results/<split>.json")
    commands.add_parser("memory", help="show past diagnoses")
    args = parser.parse_args()
    sys.stdout.reconfigure(line_buffering=True)  # show steps as they happen, even when piped

    if args.command == "list":
        for case in all_cases():
            print(f"{case.name:18} {case.truth['title']}")
    elif args.command == "run":
        raise SystemExit(asyncio.run(run_one(args)))
    elif args.command == "bench":
        chosen = [load(c) for c in args.cases] or all_cases(args.split)
        out = args.out or Path(f"results/{args.split}.json")
        asyncio.run(run_bench(chosen, out, args.model))
    elif args.command == "memory":
        for row in Memory(args.memory).all():
            mark = "fixed" if row["verified"] else "not fixed"
            print(f"#{row['id']} {row['created']} {row['design']} ({mark}): {row['root_cause']}")
