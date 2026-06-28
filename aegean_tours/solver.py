"""
aegean_tours.solver
===================
Core optimisation algorithm: minimise airborne hops while satisfying every
customer.

Algorithm — greedy constraint propagation
-----------------------------------------
**Observation**: starting from all hops assigned *by-sea* is already
optimal if every customer has at least one *by-sea* preference satisfied.
The only hops that must be flipped to *airborne* are those that are
**forced** by some unsatisfied customer.

**Propagation rule** (applied repeatedly until stable):

1. If a customer's *by-sea* remaining count drops to 0 AND their single
   *airborne* preference is not yet airborne → force that hop airborne.
2. If a customer's *by-sea* remaining count drops to 0 AND they have no
   *airborne* preference → no valid itinerary exists.

Because each customer has **at most one** airborne preference, there is
never an ambiguous choice: the propagation is fully deterministic and
produces the unique minimum airborne assignment.

Complexity
----------
O(H + C × K) where K is the average number of preferences per customer.
"""

from __future__ import annotations

from collections import defaultdict, deque
from typing import Optional

from aegean_tours.models import Customer


def solve(H: int, customers: list[Customer]) -> Optional[list[bool]]:
    """
    Compute the minimum-airborne itinerary that satisfies all customers.

    Parameters
    ----------
    H : int
        Number of island hops (indices 0 … H-1).
    customers : list[Customer]

    Returns
    -------
    list[bool] or None
        Length-H list where ``True`` means *airborne* and ``False`` means
        *by-sea*.  Returns ``None`` when no valid itinerary exists.
    """
    # ------------------------------------------------------------------
    # 1. Build a reverse index:  hop → [customer indices with that hop
    #    as a by-sea preference].  Used during propagation to quickly
    #    find all customers affected when a hop turns airborne.
    # ------------------------------------------------------------------
    hop_to_bysea_customers: dict[int, list[int]] = defaultdict(list)
    for idx, cust in enumerate(customers):
        for hop in cust.by_sea_hops:
            hop_to_bysea_customers[hop].append(idx)

    # ------------------------------------------------------------------
    # 2. Mutable per-customer counter: how many of their by-sea preferred
    #    hops are still assigned by-sea?  Starts at the full count.
    # ------------------------------------------------------------------
    by_sea_remaining: list[int] = [len(c.by_sea_hops) for c in customers]

    # ------------------------------------------------------------------
    # 3. Final hop assignment  (False = by-sea, True = airborne).
    #    Initialised to all False (all by-sea).
    # ------------------------------------------------------------------
    hops: list[bool] = [False] * H

    # Deduplication set + FIFO queue for hops scheduled to turn airborne
    forced: set[int] = set()
    queue: deque[int] = deque()

    def schedule_airborne(hop: int) -> None:
        """Idempotently queue *hop* to be assigned airborne."""
        if hop not in forced:
            forced.add(hop)
            queue.append(hop)

    # ------------------------------------------------------------------
    # 4. Seed: customers with *zero* by-sea preferences are immediately
    #    unsatisfied → their single airborne preference must be forced.
    # ------------------------------------------------------------------
    for idx, cust in enumerate(customers):
        if by_sea_remaining[idx] == 0:
            if cust.airborne_hop is None:
                return None  # No preferences at all that can be met
            schedule_airborne(cust.airborne_hop)

    # ------------------------------------------------------------------
    # 5. Propagation loop
    # ------------------------------------------------------------------
    while queue:
        hop = queue.popleft()

        if hops[hop]:           # Already airborne — skip duplicate
            continue

        hops[hop] = True        # Flip this hop to airborne

        # Notify every customer that relied on (hop, by-sea)
        for cust_idx in hop_to_bysea_customers[hop]:
            by_sea_remaining[cust_idx] -= 1

            if by_sea_remaining[cust_idx] == 0:
                # All by-sea options for this customer are now exhausted
                cust = customers[cust_idx]
                ap   = cust.airborne_hop

                if ap is None:
                    return None  # No airborne fallback → unsatisfiable

                if not hops[ap]:
                    schedule_airborne(ap)  # Force the airborne fallback
                # else: ap is already airborne → customer is satisfied ✓

    return hops

