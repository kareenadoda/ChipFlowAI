"""Load a failing design from disk."""

import json
from dataclasses import dataclass
from pathlib import Path

CASES_DIR = Path(__file__).resolve().parents[2] / "cases"


@dataclass(frozen=True)
class Case:
    path: Path

    @property
    def name(self) -> str:
        return self.path.name

    def read(self, file: str) -> str:
        return (self.path / file).read_text()

    @property
    def truth(self) -> dict:
        """The known bug. Only the benchmark and tests read this, never the agent."""
        return json.loads(self.read("truth.json"))


def load(name: str) -> Case:
    """Accept a bundled case's name or a path to any folder with the same three files."""
    for case in all_cases():
        if case.name == name:
            return case
    if (Path(name) / "design.v").is_file():
        return Case(Path(name).resolve())
    raise SystemExit(f"No case {name!r}. Available: {', '.join(c.name for c in all_cases())}")


def all_cases(split: str = "*") -> list[Case]:
    """Bundled cases. Splits: "dev" (used while building) and "heldout" (scored once)."""
    return [Case(p.parent) for p in sorted(CASES_DIR.glob(f"{split}/*/design.v"))]
