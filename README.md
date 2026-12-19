# ChipFlow AI

A stateful agent that debugs failing hardware simulations. Give it a broken Verilog design, its
testbench and its specification. It runs the simulation, reads the waveform and the spec, proposes
a fix, and checks that fix in a real simulator before it reports success.

It runs on a laptop with a local model, so there are no API keys or costs.

**Stack:** Python, LangGraph, MCP, SQLite, Icarus Verilog, Ollama (`qwen3:8b`)

## How it works

```mermaid
flowchart LR
    recall --> investigate
    investigate <--> tools[MCP tools]
    investigate --> diagnose --> verify
    verify -- fix passes, or 3 attempts used --> remember
    verify -- fix fails --> reflect --> investigate
    remember -.-> db[(SQLite)] -.-> recall
```

| Step | What happens |
|---|---|
| Recall | Looks up similar failures from earlier sessions. Only simulator-confirmed fixes are reused. |
| Investigate | The model chooses tools: run the simulation, read the code, search the spec, inspect signals. |
| Diagnose | It writes a root cause and a one-place code change, as structured output. |
| Verify | The change is applied to a temporary copy and simulated. The model doesn't get a vote. |
| Reflect | On failure it sees the result, what it already tried, and any "evidence" it quoted that no tool returned. |
| Remember | The outcome is saved to SQLite. |

## Results

Each case is a small circuit with one known bug. A case counts as solved only if the fixed design
passes its testbench. All three systems use the same model.

**Held-out set** (10 cases, run once, after the agent's code was frozen):

| | Single prompt | Single prompt, 3 tries | ChipFlow agent |
|---|---|---|---|
| Bugs fixed | 4 / 10 | 5 / 10 | 5 / 10 |
| Fixed on the first attempt | 4 / 10 | 4 / 10 | 4 / 10 |
| Median time per case | 11.4 s | 20.8 s | 66.9 s |
| Mean tokens per case | 1,300 | 2,912 | 14,275 |
| Mean tool calls per case | 0 | 0 | 7.2 |

**Development set** (13 cases, used while improving the agent, so this flatters it):

| | Single prompt | Single prompt, 3 tries | ChipFlow agent |
|---|---|---|---|
| Bugs fixed | 6 / 13 | 8 / 13 | 9 / 13 |
| Fixed on the first attempt | 6 / 13 | 6 / 13 | 8 / 13 |
| Median time per case | 12.6 s | 20.6 s | 46.9 s |
| Mean tokens per case | 1,329 | 2,745 | 10,708 |
| Mean tool calls per case | 0 | 0 | 5.8 |

### What I take from this

- **On unseen bugs the agent ties with simply retrying the prompt**, at about 5 times the tokens.
  These files are small enough to fit in one prompt, so choosing what to look at gains little.
- **They solve different bugs.** On the held-out set only the agent fixed `clock_divider` and
  `lifo_stack`, and only the single prompt fixed `parity_frame` and `rotate_left`.
- **What the agent is shown matters more than how many steps it takes.** The first version solved
  6 of 13 development cases. Clearing failed attempts out of the final prompt and varying the
  retries gave 7. Removing the model's own commentary and searching the spec by the names of the
  failing checks gave 9.

### Limits

- 23 small cases and one run each, so a difference of one or two cases is not meaningful.
- The bugs were planted, one per design. Real designs are larger and messier.
- A passing testbench doesn't prove that the stated root cause is right.
- Timings are from one laptop in normal use. The 3-try runs follow the single-prompt runs and
  reuse Ollama's prompt cache, which makes them look slightly faster than they are.
- The benchmark runs without memory, because remembering a case's answer would make a repeat run
  meaningless. Memory's effect on accuracy hasn't been measured.

Every answer is in [`results/`](results), including the two earlier development runs.

## Try it

You need [uv](https://docs.astral.sh/uv/), [Ollama](https://ollama.com) and Icarus Verilog.

```bash
brew install icarus-verilog      # Ubuntu: sudo apt install iverilog
ollama pull qwen3:8b

uv run chipflow list             # the bundled broken designs
uv run chipflow run pwm          # watch the agent debug one
uv run chipflow memory           # what it remembers
uv run chipflow bench --split heldout
uv run pytest                    # no model needed
```

To debug your own design, pass a folder that contains `design.v`, `tb.v` and `spec.md`. The
testbench's top module must be called `tb`, name the design instance `dut`, write `wave.vcd`, and
print `RESULT: PASS` when everything matches. Use `--model` to try another Ollama model.

A real run, shortened:

```
[recall]      0 similar past bug(s) in memory
[investigate] run_simulation()
[investigate] read_design()
[investigate] search_spec(query='top after push and pop')
[investigate] read_waveform(start_ns=20, end_ns=100, signals=['top', 'depth', 'top_idx'])
[diagnose]    ... the index should be `depth - 1` to access the most recently pushed value ...
              - wire [1:0] top_idx = depth[1:0];
              + wire [1:0] top_idx = depth - 1;
[verify]      RESULT: PASS

FIXED in 1 attempt(s), 25s, 5977 tokens, 5 tool calls
```

## Code map

| File | Purpose |
|---|---|
| `src/chipflow/agent.py` | The LangGraph state machine |
| `src/chipflow/server.py` | MCP server with the six debugging tools |
| `src/chipflow/sim.py` | Runs Icarus Verilog and applies patches safely |
| `src/chipflow/waveform.py` | Reads signal values from VCD files |
| `src/chipflow/search.py`, `memory.py` | Spec search and long-term memory, both on SQLite FTS5 |
| `src/chipflow/baseline.py`, `bench.py` | The comparison systems and the benchmark |
| `cases/` | 23 broken designs. `truth.json` holds the answer, and no tool exposes it. |

Built in December 2026 with help from Claude Code.
