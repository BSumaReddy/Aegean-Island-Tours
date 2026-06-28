"""
aegean_tours.formatter
======================
Converts a solver result (list of booleans) into the required output string.

Output format (from spec)
-------------------------
H pairs separated by ", ".  Each pair is "<hop_index> <transport>" where
transport is either ``airborne`` or ``by-sea``.

Example::

    0 by-sea, 1 by-sea, 2 airborne, 3 by-sea, 4 by-sea, 5 by-sea
"""

from __future__ import annotations

_AIRBORNE = "airborne"
_BY_SEA   = "by-sea"


def format_itinerary(H: int, hops: list[bool]) -> str:
    """
    Render the itinerary as the required output string.

    Parameters
    ----------
    H    : int
        Number of hops.  Must equal ``len(hops)``.
    hops : list[bool]
        Length-H list where ``True`` = airborne, ``False`` = by-sea.

    Returns
    -------
    str
        The formatted itinerary, e.g.
        ``"0 by-sea, 1 by-sea, 2 airborne, 3 by-sea"``.

    Raises
    ------
    ValueError
        If ``len(hops) != H``.
    """
    if len(hops) != H:
        raise ValueError(
            f"len(hops) = {len(hops)} does not match H = {H}."
        )

    pairs = [
        f"{h} {_AIRBORNE if hops[h] else _BY_SEA}"
        for h in range(H)
    ]
    return ", ".join(pairs)

