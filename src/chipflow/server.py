"""MCP server that gives an agent hardware-debugging tools for one case.

Run it with: python -m chipflow.server <case name or folder>
It never exposes truth.json, so the agent can't look up the answer.
"""

import sys

from mcp.server.fastmcp import FastMCP

from . import search, waveform
from .cases import Case, load
from .sim import PatchError, SimResult, apply_patch, simulate


def build_server(case: Case) -> FastMCP:
    server = FastMCP("chipflow", log_level="WARNING")
    design, testbench = case.read("design.v"), case.read("tb.v")
    cached: list[SimResult] = []

    def original() -> SimResult:
        if not cached:
            cached.append(simulate(design, testbench))
        return cached[0]

    def numbered(text: str) -> str:
        return "\n".join(f"{i:3} | {line}" for i, line in enumerate(text.splitlines(), 1))

    @server.tool()
    def run_simulation() -> str:
        """Run the testbench on the current design and return the log, including mismatches."""
        return original().log

    @server.tool()
    def read_design() -> str:
        """Read the Verilog source of the design being debugged, with line numbers."""
        return numbered(design)

    @server.tool()
    def read_testbench() -> str:
        """Read the testbench, to see what is driven and checked. The testbench is correct."""
        return numbered(testbench)

    @server.tool()
    def search_spec(query: str) -> str:
        """Search the specification for the behaviour the design should have."""
        hits = search.search_spec(case.read("spec.md"), query)
        if not hits:
            headings = [h for h, _ in search.split_sections(case.read("spec.md"))]
            return "No match. Sections available: " + ", ".join(headings)
        return "\n\n".join(f"## {heading}\n{body}" for heading, body in hits)

    @server.tool()
    def read_waveform(signals: list[str], start_ns: float, end_ns: float) -> str:
        """Show the values of signals between two times, for example just before a mismatch."""
        if not original().vcd:
            return "No waveform was recorded, because the design did not run."
        return waveform.table(original().vcd, signals, start_ns, end_ns)

    @server.tool()
    def test_fix(old_code: str, new_code: str) -> str:
        """Try a fix on a temporary copy: replace old_code with new_code and rerun the tests."""
        try:
            patched = apply_patch(design, old_code, new_code)
        except PatchError as error:
            hint = ""
            if " ".join(old_code.split()) in " ".join(testbench.split()):
                hint = " That code is in the testbench, which is correct. The bug is in the design."
            return f"PATCH ERROR: {error}{hint}"
        return simulate(patched, testbench).log

    return server


if __name__ == "__main__":
    build_server(load(sys.argv[1])).run()
