"""
aegean_tours.parser
===================
Parses and validates the problem-instance input format.

Input format (from spec)
------------------------
Line 1  : integer H  – number of island hops
Line 2  : integer C  – number of customers (0 ≤ C ≤ 250)
Lines 3…: one line per customer, e.g.::

    0 by-sea, 2 by-sea, 3 by-sea
    0 by-sea, 5 airborne
    2 airborne
"""

from __future__ import annotations

import sys
from typing import IO

from aegean_tours.models import Customer

_TRANSPORT_AIRBORNE = "airborne"
_TRANSPORT_BY_SEA   = "by-sea"
_MAX_CUSTOMERS      = 250


def parse_input(source: IO[str]) -> tuple[int, list[Customer]]:
    """
    Read and validate a problem instance from *source*.

    Raises
    ------
    ValueError
        If any spec rule is violated (H<0, C>250, hop out of range,
        duplicate pair, more than one airborne pref, unknown transport, etc.)
    """
    lines: list[str] = [ln.strip() for ln in source if ln.strip()]

    if len(lines) < 2:
        raise ValueError("Input must contain at least two lines (H and C).")

    # ── Validate H ────────────────────────────────────────────────────────
    H = _parse_int(lines[0], "H (number of hops)")
    if H < 0:
        raise ValueError(f"H must be >= 0, got {H}.")

    # ── Validate C ────────────────────────────────────────────────────────
    C = _parse_int(lines[1], "C (number of customers)")
    if C < 0:
        raise ValueError(f"C must be >= 0, got {C}.")
    if C > _MAX_CUSTOMERS:
        raise ValueError(
            f"C must be <= {_MAX_CUSTOMERS} (spec limit), got {C}."
        )
    if len(lines) < 2 + C:
        raise ValueError(
            f"Expected {C} customer line(s), found only {len(lines) - 2}."
        )

    customers: list[Customer] = []
    for i in range(C):
        customers.append(_parse_customer_line(lines[2 + i], line_no=i + 3, H=H))

    return H, customers


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _parse_int(text: str, label: str) -> int:
    try:
        return int(text)
    except ValueError:
        raise ValueError(f"Expected integer for {label}, got: {text!r}")


def _parse_customer_line(line: str, line_no: int, H: int) -> Customer:
    """Parse and validate one customer preference line."""
    airborne_hop: int | None = None
    by_sea_hops: list[int]   = []
    seen_pairs: set           = set()   # detect duplicate (hop, transport)

    for token in line.split(", "):
        token = token.strip()
        if not token:
            continue

        parts = token.split(" ", 1)
        if len(parts) != 2:
            raise ValueError(
                f"Line {line_no}: malformed preference token {token!r}. "
                "Expected '<hop_number> <transport>'."
            )

        hop       = _parse_int(parts[0], f"hop number on line {line_no}")
        transport = parts[1].strip()

        # validate hop range
        if hop < 0 or hop >= H:
            raise ValueError(
                f"Line {line_no}: hop {hop} is out of range "
                f"(valid: 0 to {H - 1})."
            )

        # validate transport keyword
        if transport not in (_TRANSPORT_AIRBORNE, _TRANSPORT_BY_SEA):
            raise ValueError(
                f"Line {line_no}: unknown transport {transport!r}. "
                f"Use '{_TRANSPORT_AIRBORNE}' or '{_TRANSPORT_BY_SEA}'."
            )

        # detect duplicate (hop, transport) pair
        pair = (hop, transport)
        if pair in seen_pairs:
            raise ValueError(
                f"Line {line_no}: duplicate pair ({hop}, {transport})."
            )
        seen_pairs.add(pair)

        # store preference
        if transport == _TRANSPORT_AIRBORNE:
            if airborne_hop is not None:
                raise ValueError(
                    f"Line {line_no}: more than one airborne preference "
                    "(spec allows at most one per customer)."
                )
            airborne_hop = hop
        else:
            by_sea_hops.append(hop)

    return Customer(airborne_hop, by_sea_hops)


def parse_file(path: str) -> tuple[int, list[Customer]]:
    """Convenience wrapper: open *path* and call :func:`parse_input`."""
    with open(path, "r", encoding="utf-8") as fh:
        return parse_input(fh)


def parse_stdin() -> tuple[int, list[Customer]]:
    """Convenience wrapper: read from :data:`sys.stdin`."""
    return parse_input(sys.stdin)
