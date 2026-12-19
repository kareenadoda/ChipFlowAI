"""Run a Verilog design against its testbench with Icarus Verilog."""

import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

TIMEOUT_S = 10
# Patches come from a model, so they may only use harmless system functions and no
# compiler directives (`include, for example, could read files off the disk).
SAFE_SYSTEM_CALLS = {"$signed", "$unsigned", "$clog2"}


class PatchError(ValueError):
    """The proposed edit can't be applied to the design."""


@dataclass
class SimResult:
    passed: bool
    log: str
    vcd: str = ""


def simulate(design: str, testbench: str) -> SimResult:
    """Compile and run in a throwaway folder, so a case's own files never change."""
    for tool in ("iverilog", "vvp"):
        if not shutil.which(tool):
            raise RuntimeError(f"{tool} not found. Install Icarus Verilog first.")

    with tempfile.TemporaryDirectory(prefix="chipflow-") as tmp:
        work = Path(tmp)
        (work / "design.v").write_text(design)
        (work / "tb.v").write_text(testbench)
        # tb.v goes first so its `timescale also applies to the design.
        build = [
            "iverilog",
            "-g2012",
            "-Wall",
            "-Wno-timescale",
            "-s",
            "tb",
            "-o",
            "sim",
            "tb.v",
            "design.v",
        ]
        try:
            compiled = subprocess.run(
                build, cwd=work, capture_output=True, text=True, timeout=TIMEOUT_S
            )
            if compiled.returncode:
                return SimResult(False, "COMPILE ERROR\n" + compiled.stderr.strip())
            ran = subprocess.run(
                ["vvp", "-n", "sim"], cwd=work, capture_output=True, text=True, timeout=TIMEOUT_S
            )
        except subprocess.TimeoutExpired:
            return SimResult(False, f"TIMEOUT after {TIMEOUT_S}s (possible infinite loop)")

        noise = re.compile(r"VCD info|.*\$finish called at")
        lines = [x for x in ran.stdout.splitlines() if not noise.match(x)]
        passed = ran.returncode == 0 and any(x.strip() == "RESULT: PASS" for x in lines)
        wave = work / "wave.vcd"
        return SimResult(passed, "\n".join(lines), wave.read_text() if wave.exists() else "")


def _pattern(code: str) -> re.Pattern:
    """Match code while ignoring differences in whitespace."""
    return re.compile(r"\s+".join(re.escape(part) for part in code.split()))


def apply_patch(design: str, old_code: str, new_code: str) -> str:
    """Replace old_code, which must occur exactly once, with new_code."""
    if not old_code.strip():
        raise PatchError("old_code is empty")
    if old_code.split() == new_code.split():
        raise PatchError("old_code and new_code are the same, so this fix changes nothing")
    unsafe = set(re.findall(r"\$\w+", new_code)) - SAFE_SYSTEM_CALLS
    if unsafe or "`" in new_code:
        raise PatchError("new_code may not use compiler directives or system tasks")
    # Prefer an exact match; fall back to one that ignores spacing.
    old_code = old_code.strip()
    matches = list(re.finditer(re.escape(old_code), design)) or list(
        _pattern(old_code).finditer(design)
    )
    if len(matches) != 1:
        raise PatchError(
            f"old_code matches {len(matches)} places in the design; it must match exactly one. "
            "Copy it exactly from the file, without line numbers."
        )
    start, end = matches[0].span()
    return design[:start] + new_code.strip() + design[end:]
