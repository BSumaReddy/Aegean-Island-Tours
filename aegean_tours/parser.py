"""
aegean_tours.parser
===================
Parses the problem-instance input format into a list of :class:`Customer`
objects.

Input format (from spec)
------------------------
Line 1  : integer H  – number of island hops
Line 2  : integer C  – number of customers
Lines 3…: one line per customer, e.g.::

    0 by-sea, 2 by-sea, 3 by-sea
    0 by-sea, 5 airborne
    2 airborne
"""

from __future__ import annotations

import sys
from typing import IO

from aegean_tours.models import Customer

# Accepted transport keywords (spec uses 'airborne' and 'by-sea')
_TRANSPORT_AIRBORNE = "airborne"
_TRANSPORT_BY_SEA   = "by-sea"


def parse_input(source: IO[str]) -> tuple[int, list[Customer]]:
    """
    Read a problem instance from *source*.

    Parameters
    ----------
    source : file-like object (text mode)
        Any readable stream: ``sys.stdin``, an opened file, or a
        ``io.StringIO`` object (useful for testing).

    Returns
    -------
    H : int
        Total number of island hops.
    customers : list[Customer]

    Raises
    ------
    ValueError
        If the input is structurally malformed.
    """
    # Read all non-blank lines, stripping trailing newlines / whitespace
    lines: list[str] = [ln.strip() for ln in source if ln.strip()]

    if len(lines) < 2:
        raise ValueError("Input must contain at least two lines (H and C).")

    H = _parse_int(lines[0], "H (number of hops)")
    C = _parse_int(lines[1], "C (number of customers)")

    if len(lines) < 2 + C:
        raise ValueError(
            f"Expected {C} customer line(s), found only {len(lines) - 2}."
        )

    customers: list[Customer] = []
    for i in range(C):
        customers.append(_parse_customer_line(lines[2 + i], line_no=i + 3))

    return H, customers


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _parse_int(text: str, label: str) -> int:
    try:
        return int(text)
    except ValueError:
        raise ValueError(f"Expected integer for {label}, got: {text!r}")


def _parse_customer_line(line: str, line_no: int) -> Customer:
    """Parse a single customer preference line into a :class:`Customer`."""
    airborne_hop: int | None = None
    by_sea_hops: list[int] = []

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

        if transport == _TRANSPORT_AIRBORNE:
            airborne_hop = hop
        elif transport == _TRANSPORT_BY_SEA:
            by_sea_hops.append(hop)
        else:
            raise ValueError(
                f"Line {line_no}: unknown transport {transport!r}. "
                f"Use '{_TRANSPORT_AIRBORNE}' or '{_TRANSPORT_BY_SEA}'."
            )

    return Customer(airborne_hop, by_sea_hops)


def parse_file(path: str) -> tuple[int, list[Customer]]:
    """Convenience wrapper: open *path* and call :func:`parse_input`."""
    with open(path, "r", encoding="utf-8") as fh:
        return parse_input(fh)


def parse_stdin() -> tuple[int, list[Customer]]:
    """Convenience wrapper: read from :data:`sys.stdin`."""
    return parse_input(sys.stdin)

