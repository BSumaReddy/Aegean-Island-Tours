"""
aegean_tours.cli
================
Full CLI entry point — handles all input modes, logging, error handling.

Called by:
  • python3 main.py [file]           (top-level launcher)
  • python3 -m aegean_tours [file]   (module mode)
"""

from __future__ import annotations

import io
import sys
import select
import logging

from aegean_tours.parser    import parse_input, parse_file
from aegean_tours.solver    import solve
from aegean_tours.formatter import format_itinerary

# ---------------------------------------------------------------------------
# Logging — file only (stdout stays clean per spec)
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("aegean_tours.log", mode="w", encoding="utf-8"),
    ]
)
log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Built-in spec example (used when no argument and no piped stdin)
# ---------------------------------------------------------------------------

_EXAMPLE_INPUT = """\
6
4
0 by-sea, 2 by-sea, 3 by-sea
0 by-sea, 5 airborne
0 airborne, 5 by-sea
2 airborne
"""

# ---------------------------------------------------------------------------
# Output helper
# ---------------------------------------------------------------------------

def _write_output(result_str: str) -> None:
    """Print to stdout (spec) and save to output.txt."""
    print(result_str)
    with open("output.txt", "w", encoding="utf-8") as f:
        f.write(result_str + "\n")
    log.info(f"Result saved to output.txt: {result_str}")

# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

def main() -> None:
    """Parse input, solve, and print the result to stdout."""
    try:
        # Mode 1: file argument  →  python3 main.py input.txt
        if len(sys.argv) > 1:
            filename = sys.argv[1]
            log.info(f"Reading input from file: {filename}")
            try:
                H, customers = parse_file(filename)
            except FileNotFoundError:
                log.error(f"File not found: {filename}")
                sys.exit(f"ERROR: File '{filename}' not found.")

        # Mode 2: piped stdin  →  python3 main.py < input.txt
        elif select.select([sys.stdin], [], [], 0)[0]:
            log.info("Reading input from stdin")
            H, customers = parse_input(sys.stdin)

        # Mode 3: no argument (PyCharm / bare terminal) → built-in example
        else:
            log.info("No input given — using built-in spec example")
            H, customers = parse_input(io.StringIO(_EXAMPLE_INPUT))

        # Solve
        result = solve(H, customers)

        # Output
        if result is None:
            _write_output("NO ITINERARY")
        else:
            _write_output(format_itinerary(H, result))

    except ValueError as e:
        log.error(f"Input validation error: {e}")
        sys.exit(f"ERROR: {e}")
    except Exception as e:
        log.exception(f"Unexpected error: {e}")
        sys.exit(f"ERROR: {e}")
