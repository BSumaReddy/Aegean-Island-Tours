# Aegean Island Tours — Itinerary Optimiser

## Overview

A Python program that produces the optimal island-tour itinerary for the Aegean Sea.

Given **H** hops between islands and **C** tour-operator customers (each with preferred transport choices), the program:

- Assigns every hop as either **airborne** or **by-sea**
- Ensures **every customer** is satisfied (at least one of their preferences matches)
- **Minimises** the number of airborne hops
- Outputs `NO ITINERARY` when the requirements are impossible to satisfy

---

## Requirements

| Item | Detail |
|------|--------|
| Language | Python 3.10 or higher |
| Runtime dependencies | **None** — standard library only |
| Test dependency | `pytest` (optional) |

Check your Python version:
```bash
python3 --version   # must be ≥ 3.10
```

---

## Setup

No installation is required to run the program.

```bash
# Clone or unzip the project
cd Aegean-Island-Tours

# Run immediately — no pip install needed
python3 main.py examples/example1.txt
```

To run the tests:
```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest tests/ -v
```

---

## Running the program

### From a text file (recommended)
```bash
python3 main.py examples/example1.txt
```

### From stdin
```bash
python3 main.py < examples/example1.txt
```

### In PyCharm
1. Open `Run → Edit Configurations`
2. Set **Script**: `main.py`
3. Set **Parameters**: `examples/example1.txt`
4. Set **Working directory**: project root
5. Click ▶ Run

---

## Input format

```
6                                ← Line 1: H (number of hops, 0-indexed)
4                                ← Line 2: C (number of customers)
0 by-sea, 2 by-sea, 3 by-sea    ← Customer 1 preferences
0 by-sea, 5 airborne             ← Customer 2 preferences
0 airborne, 5 by-sea             ← Customer 3 preferences
2 airborne                       ← Customer 4 preferences
```

**Rules:**
- Each preference pair is `<hop_number> <transport>`
- Transport is `airborne` or `by-sea`
- Pairs on a line are separated by `, ` (comma + space)
- Each customer has **at most one** airborne preference
- Each customer has **at least one** preference

---

## Output format

**Valid itinerary** — all H hops listed in order:
```
0 by-sea, 1 by-sea, 2 airborne, 3 by-sea, 4 by-sea, 5 by-sea
```

**No solution:**
```
NO ITINERARY
```

---

## Examples

### Example 1 — Spec example
**Input** (`examples/example1.txt`):
```
6
4
0 by-sea, 2 by-sea, 3 by-sea
0 by-sea, 5 airborne
0 airborne, 5 by-sea
2 airborne
```
**Output:**
```
0 by-sea, 1 by-sea, 2 airborne, 3 by-sea, 4 by-sea, 5 by-sea
```
Customer 4 forces hop 2 airborne. All others are satisfied by by-sea hops. **1 airborne hop** (minimum).

### Example 2 — No itinerary possible
**Input** (`examples/example2_no_itinerary.txt`):
```
3
2
0 airborne
0 by-sea
```
**Output:**
```
NO ITINERARY
```
Customer 1 forces hop 0 airborne. Customer 2 only wants hop 0 by-sea → impossible.

---

## Algorithm

**Greedy constraint propagation** — time complexity O(H + C × K).

### Key insight
Starting with every hop assigned **by-sea** is already the optimal minimum (0 airborne hops). The only hops that must become airborne are those **forced** by customers who cannot be satisfied any other way.

### Steps

| Step | Description |
|------|-------------|
| **1. Initialise** | All H hops = `by-sea`. Count how many by-sea preferences each customer has. |
| **2. Seed** | Find customers with zero by-sea preferences → they can only be satisfied by making their airborne preference hop airborne. Queue those hops. |
| **3. Propagate** | Dequeue a hop → mark it airborne → for every customer who wanted that hop by-sea, decrement their by-sea count. If a customer's count hits 0 → queue their airborne preference (or return `NO ITINERARY` if none). |
| **4. Terminate** | Queue empty → all customers satisfied → output. |

### Why it produces the minimum
Every hop the algorithm forces airborne is **strictly necessary** — removing it would leave at least one customer unsatisfied. Because each customer has **at most one** airborne preference, there are never arbitrary choices; the propagation is fully deterministic.

---

## Project structure

```
Aegean-Island-Tours/
│
├── main.py                    ← THE file to run — fully self-contained
│
├── aegean_tours/              ← Package (used by tests)
│   ├── __init__.py
│   ├── __main__.py            ← enables python3 -m aegean_tours
│   ├── cli.py                 ← entry point used by package
│   ├── models.py              ← Customer class
│   ├── parser.py              ← input parsing
│   ├── solver.py              ← optimisation algorithm
│   └── formatter.py           ← output formatting
│
├── tests/                     ← pytest test suite (30 tests)
│   ├── test_parser.py
│   ├── test_solver.py
│   └── test_formatter.py
│
├── examples/
│   ├── example1.txt           ← spec example input
│   └── example2_no_itinerary.txt
│
├── README.md                  ← this file
├── DOCUMENTATION.md           ← detailed technical documentation
├── DEVELOPER_GUIDE.md         ← developer API reference
├── requirements.txt           ← pytest (test-only)
├── pyproject.toml             ← package metadata
└── .gitignore                 ← excludes generated files
```

---

## Test results

```
30 passed in 0.05s
```

Run with:
```bash
pytest tests/ -v
```
