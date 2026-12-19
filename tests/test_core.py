"""Checks that need the simulator but not a language model."""

import pytest

from chipflow.cases import all_cases, load
from chipflow.memory import Memory
from chipflow.search import search_spec
from chipflow.sim import PatchError, apply_patch, simulate
from chipflow.waveform import parse_vcd, table


@pytest.mark.parametrize("case", all_cases(), ids=lambda c: c.name)
def test_every_case_fails_and_its_known_fix_passes(case):
    design, tb, truth = case.read("design.v"), case.read("tb.v"), case.truth
    assert not simulate(design, tb).passed
    assert simulate(apply_patch(design, truth["buggy"], truth["fixed"]), tb).passed


def test_patch_ignores_whitespace_but_needs_one_match():
    assert apply_patch("a  <=\n b;", "a <= b;", "a <= c;") == "a <= c;"
    with pytest.raises(PatchError, match="matches 2"):
        apply_patch("x; x;", "x;", "y;")
    with pytest.raises(PatchError, match="matches 0"):
        apply_patch("x;", "z;", "y;")


@pytest.mark.parametrize("code", ['`include "/etc/passwd"', '$fopen("x")', "$finish;"])
def test_patch_rejects_unsafe_code(code):
    with pytest.raises(PatchError):
        apply_patch("a;", "a;", code)


def test_broken_verilog_is_a_failure_not_a_crash():
    result = simulate("module oops(", load("pwm").read("tb.v"))
    assert not result.passed and result.log.startswith("COMPILE ERROR")


def test_waveform_reads_internal_signals():
    case = load("decade_counter")
    vcd = simulate(case.read("design.v"), case.read("tb.v")).vcd
    values = {v for _, v in parse_vcd(vcd)["tb.dut.count"]}
    assert "10" in values  # the bug: the counter reaches an eleventh state
    assert "t_ns | count | en" in table(vcd, ["count", "en"], 0, 100)
    assert "No signal named 'nope'" in table(vcd, ["nope"], 0, 100)


def test_spec_search_finds_the_relevant_section():
    spec = load("uart_tx").read("spec.md")
    assert search_spec(spec, "order of data bits")[0][0] == "Frame format"
    assert search_spec(spec, "!!!") == []


def test_memory_survives_reopening_and_hides_unverified_fixes(tmp_path):
    path = tmp_path / "m.db"
    first = Memory(path)
    first.save("fifo", "FAIL full expected 0", "full is early", "a", "b", True)
    first.save("fifo", "FAIL full expected 0", "a wrong guess", "a", "c", False)
    first.close()
    found = Memory(path).recall("full flag FAIL")
    assert [r["root_cause"] for r in found] == ["full is early"]
