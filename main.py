#!/usr/bin/env python3
"""
Aegean Island Tours — Itinerary Optimiser
==========================================
Reads input from a text file (argument) or stdin.

Usage:
    python3 main.py input.txt      # text file
    python3 main.py < input.txt    # stdin
    python3 main.py                # runs built-in example (PyCharm)

Output (stdout): ONLY the itinerary or NO ITINERARY  ← spec requirement
Logs:            aegean_tours.log  (debug info, errors)
Saved result:    output.txt
"""

import sys
import select
import logging
from collections import defaultdict, deque

# ---------------------------------------------------------------------------
# LOGGING — writes to aegean_tours.log (NOT stdout, so output stays clean)
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("aegean_tours.log", mode="w", encoding="utf-8"),
        # NOTE: stderr handler removed so PyCharm console shows only the result
    ]
)
log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# INPUT — parse and validate H, C and customer preferences
# ---------------------------------------------------------------------------

def read_input(source):
    """
    Parse and validate the problem instance.

    Spec rules checked:
      - H must be a non-negative integer
      - C must be 0 ≤ C ≤ 250
      - Each customer has at least 1 preference
      - Each customer has at most 1 airborne preference
      - Each (hop, transport) pair occurs at most once per customer
      - Hop indices must be in range 0..H-1
      - Transport must be 'airborne' or 'by-sea'

    Returns
    -------
    H         : int
    customers : list of dicts  {"airborne": int|None, "by_sea": set[int]}

    Raises
    ------
    ValueError  — if any validation rule is violated
    """
    lines = [line.strip() for line in source if line.strip()]

    # ── Validate H ────────────────────────────────────────────────────────
    if len(lines) < 2:
        raise ValueError("Input must have at least 2 lines (H and C).")

    try:
        H = int(lines[0])
    except ValueError:
        raise ValueError(f"Line 1: H must be an integer, got '{lines[0]}'.")
    if H < 0:
        raise ValueError(f"Line 1: H must be >= 0, got {H}.")

    # ── Validate C ────────────────────────────────────────────────────────
    try:
        C = int(lines[1])
    except ValueError:
        raise ValueError(f"Line 2: C must be an integer, got '{lines[1]}'.")
    if C < 0:
        raise ValueError(f"Line 2: C must be >= 0, got {C}.")
    if C > 250:
        raise ValueError(f"Line 2: C must be <= 250 (spec limit), got {C}.")
    if len(lines) < 2 + C:
        raise ValueError(
            f"Expected {C} customer lines, found only {len(lines) - 2}."
        )

    log.debug(f"Parsed header: H={H}, C={C}")

    # ── Parse and validate each customer ──────────────────────────────────
    customers = []
    for i in range(C):
        line      = lines[2 + i]
        line_no   = i + 3
        airborne_hop = None
        by_sea_hops  = []
        seen_pairs   = set()          # detect duplicate (hop, transport) pairs

        tokens = line.split(", ")
        if not tokens or tokens == [""]:
            raise ValueError(
                f"Line {line_no}: customer {i+1} has no preferences."
            )

        for token in tokens:
            token = token.strip()
            parts = token.split(" ", 1)

            if len(parts) != 2:
                raise ValueError(
                    f"Line {line_no}: malformed token '{token}'. "
                    "Expected '<hop> <transport>'."
                )

            # validate hop number
            try:
                hop = int(parts[0])
            except ValueError:
                raise ValueError(
                    f"Line {line_no}: hop '{parts[0]}' is not an integer."
                )
            if hop < 0 or hop >= H:
                raise ValueError(
                    f"Line {line_no}: hop {hop} is out of range "
                    f"(valid: 0 to {H-1})."
                )

            # validate transport
            transport = parts[1].strip()
            if transport not in ("airborne", "by-sea"):
                raise ValueError(
                    f"Line {line_no}: unknown transport '{transport}'. "
                    "Use 'airborne' or 'by-sea'."
                )

            # detect duplicate pair
            pair = (hop, transport)
            if pair in seen_pairs:
                raise ValueError(
                    f"Line {line_no}: duplicate pair ({hop}, {transport})."
                )
            seen_pairs.add(pair)

            # store preference
            if transport == "airborne":
                if airborne_hop is not None:
                    raise ValueError(
                        f"Line {line_no}: customer {i+1} has more than one "
                        "airborne preference (spec allows at most one)."
                    )
                airborne_hop = hop
            else:
                by_sea_hops.append(hop)

        # each customer must have at least 1 preference (already guaranteed
        # by the token loop, but double-check)
        if airborne_hop is None and not by_sea_hops:
            raise ValueError(
                f"Line {line_no}: customer {i+1} has no valid preferences."
            )

        customers.append({"airborne": airborne_hop, "by_sea": set(by_sea_hops)})
        log.debug(
            f"  Customer {i+1}: airborne={airborne_hop}, "
            f"by_sea={set(by_sea_hops)}"
        )

    return H, customers


# ---------------------------------------------------------------------------
# PROCESS — find the minimum-airborne itinerary
# ---------------------------------------------------------------------------

def solve(H, customers):
    """
    Return a list of H booleans (True = airborne, False = by-sea),
    or None if no valid itinerary exists.

    Algorithm — greedy constraint propagation:
      • Start with every hop = by-sea (0 airborne hops).
      • A customer with ONLY airborne preferences forces that hop to airborne.
      • When a hop turns airborne, every customer who relied on it for by-sea
        satisfaction loses one option. If all their by-sea options are gone,
        force their single airborne preference — or return None if they have none.
      • Repeat until no more changes. Every forced hop is strictly necessary,
        so the result is the minimum airborne count.
    """
    log.debug(f"Solving: H={H}, {len(customers)} customers")

    # hop → customers that want it by-sea
    hop_to_customers = defaultdict(list)
    for idx, c in enumerate(customers):
        for hop in c["by_sea"]:
            hop_to_customers[hop].append(idx)

    by_sea_remaining = [len(c["by_sea"]) for c in customers]
    hops   = [False] * H        # False = by-sea, True = airborne
    forced = set()
    queue  = deque()

    def force_airborne(hop):
        if hop not in forced:
            log.debug(f"  Forcing hop {hop} → airborne")
            forced.add(hop)
            queue.append(hop)

    # Seed: customers with no by-sea preferences are immediately unsatisfied
    for idx, c in enumerate(customers):
        if by_sea_remaining[idx] == 0:
            if c["airborne"] is None:
                log.warning(
                    f"Customer {idx+1} has no satisfiable preference → "
                    "NO ITINERARY"
                )
                return None
            force_airborne(c["airborne"])

    # Propagate
    while queue:
        hop = queue.popleft()
        if hops[hop]:
            continue
        hops[hop] = True
        log.debug(f"  Hop {hop} set to airborne")

        for cust_idx in hop_to_customers[hop]:
            by_sea_remaining[cust_idx] -= 1
            if by_sea_remaining[cust_idx] == 0:
                fallback = customers[cust_idx]["airborne"]
                if fallback is None:
                    log.warning(
                        f"Customer {cust_idx+1} exhausted all by-sea options "
                        "and has no airborne fallback → NO ITINERARY"
                    )
                    return None
                if not hops[fallback]:
                    force_airborne(fallback)

    airborne_count = sum(hops)
    log.debug(
        f"Solution found: {airborne_count} airborne hop(s) out of {H}"
    )
    return hops


# ---------------------------------------------------------------------------
# OUTPUT — print ONLY the result to stdout + save to output.txt
# ---------------------------------------------------------------------------

def write_output(result_str):
    """
    Print result to stdout (spec requirement) and save to output.txt.
    stdout must contain ONLY the result — no extra messages.
    """
    # ── stdout: ONLY the result (spec requirement)
    print(result_str)

    # ── output.txt: saved copy
    with open("output.txt", "w", encoding="utf-8") as f:
        f.write(result_str + "\n")
    log.info(f"Result saved to output.txt: {result_str}")


def format_itinerary(H, hops):
    """Format hops list as spec output string."""
    pairs = [f"{h} {'airborne' if hops[h] else 'by-sea'}" for h in range(H)]
    return ", ".join(pairs)


# ---------------------------------------------------------------------------
# ENTRY POINT
# ---------------------------------------------------------------------------

# Built-in spec example — used when no file argument and no stdin pipe
_EXAMPLE_INPUT = """\
6
4
0 by-sea, 2 by-sea, 3 by-sea
0 by-sea, 5 airborne
0 airborne, 5 by-sea
2 airborne
"""

if __name__ == "__main__":
    try:
        # ── Mode 1: file argument  →  python3 main.py input.txt ──────────
        if len(sys.argv) > 1:
            filename = sys.argv[1]
            log.info(f"Reading input from file: {filename}")
            try:
                with open(filename, "r", encoding="utf-8") as f:
                    H, customers = read_input(f)
            except FileNotFoundError:
                log.error(f"File not found: {filename}")
                sys.exit(f"ERROR: File '{filename}' not found.")

        # ── Mode 2: stdin pipe  →  python3 main.py < input.txt ───────────
        elif select.select([sys.stdin], [], [], 0)[0]:
            log.info("Reading input from stdin")
            H, customers = read_input(sys.stdin)

        # ── Mode 3: no argument (PyCharm) → built-in spec example ────────
        else:
            log.info("No input given — using built-in spec example")
            H, customers = read_input(_EXAMPLE_INPUT.splitlines(keepends=True))

        # ── Solve ─────────────────────────────────────────────────────────
        result = solve(H, customers)

        # ── Output (stdout = spec result ONLY) ───────────────────────────
        if result is None:
            write_output("NO ITINERARY")
        else:
            write_output(format_itinerary(H, result))

    except ValueError as e:
        log.error(f"Input validation error: {e}")
        sys.exit(f"ERROR: {e}")
    except Exception as e:
        log.exception(f"Unexpected error: {e}")
        sys.exit(f"ERROR: {e}")
