"""
aegean_tours.cli
================
Command-line interface entry point.

Reads from a file argument or stdin — exactly as the spec requires.
"""

from __future__ import annotations

import sys

from aegean_tours.parser import parse_input, parse_file
from aegean_tours.solver import solve
from aegean_tours.formatter import format_itinerary


def main() -> None:
    """Parse input, solve, and print the result to stdout."""

    # ── text file passed as argument:  python3 main.py input.txt
    if len(sys.argv) > 1:
        H, customers = parse_file(sys.argv[1])

    # ── stdin:  python3 main.py < input.txt
    else:
        H, customers = parse_input(sys.stdin)

    result = solve(H, customers)

    if result is None:
        print("NO ITINERARY")
    else:
        print(format_itinerary(H, result))
