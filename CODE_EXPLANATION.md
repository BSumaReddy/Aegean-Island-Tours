# How to Explain This Code — Presentation Guide

---

## How to Start the Explanation

> *"This program solves an optimisation problem — given a set of island hops and customer
> preferences, it finds the minimum number of airborne hops while keeping every customer
> satisfied. I structured it as a proper Python package (`aegean_tours/`) so each concern
> lives in its own module and can be tested independently. I'll walk you through the code
> module by module."*

---

## Step 1 — Package / Project Structure

```
Aegean-Island-Tours/
├── main.py                  ← tiny launcher (delegates to the package)
├── requirements.txt         ← pytest only (no runtime deps)
├── aegean_tours/
│   ├── __init__.py          ← public API + version
│   ├── __main__.py          ← enables  python3 -m aegean_tours
│   ├── models.py            ← Customer data class
│   ├── parser.py            ← parse + validate input
│   ├── solver.py            ← core greedy algorithm
│   ├── formatter.py         ← format result → spec string
│   └── cli.py               ← logging, entry point, 3 input modes
└── tests/
    ├── test_parser.py       ← 21 tests
    ├── test_solver.py       ← 15 tests
    └── test_formatter.py   ←  7 tests   (43 total)
```

**Explain it as:**

> *"I kept `main.py` as a one-liner launcher so an examiner can run it immediately.
> All the real logic lives inside the `aegean_tours` package.
> Splitting into modules makes each function independently testable and follows
> the Single Responsibility Principle."*

---

## Step 2 — `models.py` — The Data Model

```python
class Customer:
    airborne_hop: int | None   # at most ONE airborne preference (spec rule)
    by_sea_hops:  frozenset    # all by-sea preferences
```

**Explain it as:**

> *"I used a `Customer` class to represent each customer's preferences cleanly.
> `airborne_hop` is `None` when the customer has no airborne preference.
> `by_sea_hops` is an immutable `frozenset` — order doesn't matter and
> frozensets give O(1) membership testing.
> Using a typed class instead of raw tuples makes the solver code readable."*

---

## Step 3 — `parser.py` — Input Parsing & Validation

```python
def parse_input(source: IO[str]) -> tuple[int, list[Customer]]:
```

**Explain it as:**

> *"This function reads and validates the problem instance from any source —
> a file, stdin, or even a `StringIO` (useful in tests).
> I separated it so it can be tested independently of the algorithm.*
>
> **What it reads:**
> - Line 1: H (number of hops)
> - Line 2: C (number of customers)
> - Lines 3 to C+2: one preference line per customer
>
> **Validations I added from the spec:**
> - H must be a non-negative integer
> - C must be between 0 and 250 (spec limit)
> - Each customer has at most 1 airborne preference
> - No duplicate (hop, transport) pairs per customer
> - Hop index must be in range 0 to H-1
> - Transport must be exactly `'airborne'` or `'by-sea'`
>
> If any rule is broken, it raises a `ValueError` with a clear error message
> that includes the exact line number."*

---

## Step 4 — `solver.py` — THE CORE ALGORITHM

```python
def solve(H: int, customers: list[Customer]) -> Optional[list[bool]]:
```

**This is the most important function. Explain it step by step:**

---

### Part A — Why I chose this algorithm

> *"I used a Greedy Constraint Propagation algorithm.
> The key insight is: starting with ALL hops as by-sea is already the cheapest
> possible answer (0 airborne hops). I only flip a hop to airborne when a
> customer FORCES me to — when there is absolutely no other way to satisfy them.*
>
> Since each customer has AT MOST ONE airborne preference, there are NEVER any
> choices to make — every decision is deterministic and strictly necessary.
> This guarantees the result is always the MINIMUM airborne count."*

---

### Part B — Data structures inside `solve()`

> *"I use 5 data structures:*
>
> | Variable | Type | What it does |
> |----------|------|-------------|
> | `hop_to_bysea_customers` | `defaultdict(list)` | Reverse index: for each hop, which customers want it by-sea. Built once, O(1) lookup. |
> | `by_sea_remaining` | `list[int]` | Counter per customer: how many by-sea options they still have. |
> | `hops` | `list[bool]` | The final answer: True=airborne, False=by-sea. Starts all False. |
> | `forced` | `set[int]` | Hops already queued — prevents processing the same hop twice. |
> | `queue` | `deque[int]` | FIFO queue of hops to be flipped to airborne. |"*

---

### Part C — The 3 phases

> *"**Phase 1 — Seed:**
> Find any customer with zero by-sea preferences. They can only be satisfied
> by their airborne preference — so queue that hop.*
>
> **Phase 2 — Propagate:**
> Dequeue a hop → flip it to airborne → for every customer who wanted it by-sea,
> decrement their `by_sea_remaining` count → if it hits 0, force their airborne
> fallback (or return `None` if they have none).*
>
> **Phase 3 — Return:**
> Queue is empty. Every customer is satisfied. Return the hops array."*

---

### Part D — Why it returns `None` for NO ITINERARY

> *"If a customer has zero by-sea options left AND no airborne preference,
> there is literally no way to satisfy them — so the function returns `None`,
> which the CLI converts to the `'NO ITINERARY'` output."*

---

## Step 5 — `formatter.py` — Output Formatting

```python
def format_itinerary(H: int, hops: list[bool]) -> str:
```

**Explain it as:**

> *"This pure function converts the boolean list to the spec string:
> `[False, False, True, False]` → `'0 by-sea, 1 by-sea, 2 airborne, 3 by-sea'`
>
> It raises a `ValueError` if `len(hops) != H` — a defensive guard.
> Pure function = trivially testable (7 formatter unit tests with no mocking)."*

---

## Step 6 — `cli.py` — CLI Entry Point

```python
def main() -> None:
```

**Explain it as:**

> *"This is the full CLI entry point. It handles 3 input modes:*
>
> 1. **File argument** — `python3 main.py input.txt` → opens and reads the file
> 2. **stdin pipe** — `python3 main.py < input.txt` → reads from stdin (detected with `select`)
> 3. **No argument** — runs the built-in spec example (useful in PyCharm / bare terminal)*
>
> **Logging** is configured here — DEBUG level, file-only:
> - Logs write to `aegean_tours.log` (never to stdout)
> - stdout contains ONLY the spec-required result — no debug noise
> - If I printed debug messages to stdout, an automated evaluator would fail*
>
> **`_write_output()`** prints to stdout AND saves to `output.txt`.
>
> Everything is wrapped in try/except:
> - `ValueError` → validation error → prints `ERROR: <message>` and exits
> - `FileNotFoundError` → file not found → prints `ERROR`
> - Any other exception → logs full traceback to the log file"*

---

## Step 7 — `main.py` and `__main__.py` — Launchers

```python
# main.py
from aegean_tours.cli import main
if __name__ == "__main__":
    main()

# aegean_tours/__main__.py  →  enables  python3 -m aegean_tours
from aegean_tours.cli import main
if __name__ == "__main__":
    main()
```

**Explain it as:**

> *"Both launchers are one-liners — they just delegate to `cli.main()`.
> `main.py` is the top-level entry for `python3 main.py ...`.
> `__main__.py` enables `python3 -m aegean_tours ...` — a standard Python idiom
> for runnable packages."*

---

## Complete Flow Summary (say this at the end)

```
python3 main.py input.txt
         │
         ▼
   aegean_tours.cli.main()
         │
         ├─ Mode 1: parse_file(filename)
         ├─ Mode 2: parse_input(sys.stdin)
         └─ Mode 3: parse_input(StringIO(_EXAMPLE_INPUT))
                  │
                  │   aegean_tours.parser
                  ▼
           parse_input()     ← reads + validates → list[Customer]
                  │
                  │   aegean_tours.solver
                  ▼
             solve()         ← greedy constraint propagation
                  │            • all hops start as by-sea
                  │            • force airborne only when necessary
                  │            • cascade until stable or return None
                  │
                  │   aegean_tours.formatter
                  ▼
         format_itinerary()  ← list[bool] → spec string
                  │
                  │   aegean_tours.cli
                  ▼
          _write_output()    ← prints to stdout + saves output.txt
                  │
                  ▼
  "0 by-sea, 1 by-sea, 2 airborne, ..."   ← clean result only
```

---

## Key Points to Emphasise

1. **"I used only the standard library at runtime — only `pytest` in dev (`requirements.txt`)"**
2. **"The algorithm is O(H + C×K) — optimal time complexity"**
3. **"stdout contains only the spec-required output — all debug goes to `aegean_tours.log`"**
4. **"I validated every spec rule: C≤250, hop range, at most 1 airborne per customer"**
5. **"43 unit tests (21 parser + 15 solver + 7 formatter) covering all edge cases"**
6. **"Proper Python package structure — independently testable modules"**
