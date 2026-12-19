"""Read signal values out of a VCD waveform file."""

import re

UNITS_NS = {"s": 1e9, "ms": 1e6, "us": 1e3, "ns": 1.0, "ps": 1e-3, "fs": 1e-6}


def _show(bits: str) -> str:
    return str(int(bits, 2)) if set(bits) <= {"0", "1"} else bits


def parse_vcd(text: str) -> dict[str, list[tuple[float, str]]]:
    """Map each signal's full name (tb.dut.count) to its (time in ns, value) changes."""
    header, _, body = text.partition("$enddefinitions $end")
    scale = re.search(r"\$timescale\s+(\d+)\s*(\w+)", header)
    step = int(scale[1]) * UNITS_NS[scale[2]] if scale else 1.0

    names: dict[str, list[str]] = {}
    scope: list[str] = []
    for line in header.splitlines():
        word = line.split()
        if line.startswith("$scope"):
            scope.append(word[2])
        elif line.startswith("$upscope"):
            scope.pop()
        elif line.startswith("$var"):
            # $var <type> <width> <id> <name> ... $end
            names.setdefault(word[3], []).append(".".join([*scope, word[4]]))

    changes: dict[str, list[tuple[float, str]]] = {n: [] for ns in names.values() for n in ns}
    now = 0.0
    for line in body.splitlines():
        if line.startswith("#"):
            now = int(line[1:]) * step
            continue
        if line.startswith("b"):
            value, _, ident = line[1:].partition(" ")
        elif line and line[0] in "01xzXZ":
            value, ident = line[0], line[1:]
        else:
            continue
        for name in names.get(ident, []):
            changes[name].append((now, _show(value)))
    return changes


def table(vcd: str, signals: list[str], start: float, end: float, max_rows: int = 30) -> str:
    """Show how the chosen signals change between two times, one row per change."""
    waves = parse_vcd(vcd)
    inside_design = sorted(n for n in waves if n.startswith("tb.dut."))
    chosen = []
    for wanted in signals:
        options = [n for n in waves if n == wanted or n.endswith("." + wanted)]
        # Prefer the design's own signal when the testbench has one with the same name.
        options.sort(key=lambda n: (not n.startswith("tb.dut."), len(n)))
        if not options:
            return f"No signal named {wanted!r}. Signals in the design: " + ", ".join(
                n.removeprefix("tb.dut.") for n in inside_design
            )
        if options[0] not in chosen:
            chosen.append(options[0])

    def value_at(name: str, when: float) -> str:
        seen = [v for t, v in waves[name] if t <= when]
        return seen[-1] if seen else "x"

    times = sorted({t for n in chosen for t, _ in waves[n] if start <= t <= end} | {start})
    rows = [" | ".join(["t_ns", *(n.split(".")[-1] for n in chosen)])]
    rows += [" | ".join([f"{t:g}", *(value_at(n, t) for n in chosen)]) for t in times[:max_rows]]
    if len(times) > max_rows:
        rows.append(f"... {len(times) - max_rows} more rows; ask for a shorter time range")
    return "\n".join(rows)
