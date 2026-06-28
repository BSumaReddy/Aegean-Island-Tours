"""
Tests for aegean_tours.solver
==============================

Covers:
  • Spec example
  • Zero airborne (all-by-sea starts suffice)
  • Forced airborne (direct & cascading propagation)
  • NO ITINERARY (contradictions and cascade failures)
  • Edge cases (H=0, H=1, large H, deduplication, result type)
"""

import pytest
from aegean_tours.models import Customer
from aegean_tours.solver import solve


# ---------------------------------------------------------------------------
# Helper to build Customer lists quickly
# ---------------------------------------------------------------------------

def _c(airborne=None, by_sea=()):
    """Shorthand: Customer(airborne_hop=airborne, by_sea_hops=by_sea)."""
    return Customer(airborne_hop=airborne, by_sea_hops=list(by_sea))


# ---------------------------------------------------------------------------
# Spec example
# ---------------------------------------------------------------------------

class TestSpecExample:

    def test_output_matches_spec(self):
        H = 6
        customers = [
            _c(by_sea=(0, 2, 3)),          # customer 0
            _c(airborne=5, by_sea=(0,)),   # customer 1
            _c(airborne=0, by_sea=(5,)),   # customer 2
            _c(airborne=2),                # customer 3 – forces hop 2 airborne
        ]
        result = solve(H, customers)

        assert result is not None
        # Exactly one airborne hop: hop 2
        assert result[2] is True
        assert sum(result) == 1
        assert result == [False, False, True, False, False, False]


# ---------------------------------------------------------------------------
# Zero airborne – all customers already satisfied by by-sea
# ---------------------------------------------------------------------------

class TestZeroAirborne:

    def test_all_by_sea(self):
        H = 4
        customers = [
            _c(by_sea=(0, 1)),
            _c(by_sea=(2, 3)),
            _c(by_sea=(1, 3)),
        ]
        result = solve(H, customers)
        assert result is not None
        assert all(not h for h in result)   # every hop is by-sea
        assert sum(result) == 0

    def test_mixed_pref_satisfied_by_bysea(self):
        """Customer has both airborne and by-sea prefs; by-sea path suffices."""
        H = 3
        customers = [_c(airborne=0, by_sea=(1, 2))]
        result = solve(H, customers)
        assert result is not None
        assert sum(result) == 0   # hop 1 or 2 already satisfies them

    def test_single_customer_many_bysea_prefs(self):
        H = 5
        customers = [_c(airborne=0, by_sea=(1, 2, 3, 4))]
        result = solve(H, customers)
        assert result is not None
        assert sum(result) == 0

    def test_many_customers_all_bysea(self):
        H = 3
        customers = [
            _c(by_sea=(0, 1)),
            _c(by_sea=(1, 2)),
            _c(by_sea=(0, 2)),
        ]
        result = solve(H, customers)
        assert result is not None
        assert result == [False, False, False]


# ---------------------------------------------------------------------------
# Forced airborne – cascading propagation
# ---------------------------------------------------------------------------

class TestForcedAirborne:

    def test_single_customer_forces_one_hop(self):
        H = 3
        customers = [_c(airborne=1)]        # only airborne pref
        result = solve(H, customers)
        assert result is not None
        assert result[1] is True
        assert sum(result) == 1

    def test_two_independent_forced_hops(self):
        H = 4
        customers = [
            _c(airborne=0),                 # forces hop 0
            _c(airborne=3),                 # forces hop 3
            _c(by_sea=(0, 1, 2, 3)),        # still ok via hop 1 or 2
        ]
        result = solve(H, customers)
        assert result is not None
        assert result[0] is True
        assert result[3] is True
        assert result[1] is False
        assert sum(result) == 2

    def test_cascade_propagation(self):
        """
        Customer A forces hop 0 airborne.
        Customer B had by-sea on hops {0, 2}; loses hop 0.
        Customer C forces hop 2 airborne.
        Customer B loses hop 2 → exhausted → B forces hop 4 airborne.
        """
        H = 5
        customers = [
            _c(airborne=0),                       # A – forces hop 0
            _c(airborne=4, by_sea=(0, 2)),         # B – cascade victim
            _c(airborne=2),                        # C – forces hop 2
        ]
        result = solve(H, customers)
        assert result is not None
        assert result[0] is True
        assert result[2] is True
        assert result[4] is True
        assert sum(result) == 3

    def test_customer_satisfied_via_airborne_fallback(self):
        """
        Customer B's by-sea pref (hop 0) is forced airborne by customer A,
        but B's own airborne pref (hop 1) is also forced by customer C.
        B is satisfied via its airborne fallback.
        """
        H = 3
        customers = [
            _c(airborne=0),                  # A forces hop 0
            _c(airborne=1, by_sea=(0,)),     # B: loses hop 0, falls back to hop 1
            _c(airborne=1),                  # C forces hop 1
        ]
        result = solve(H, customers)
        assert result is not None
        assert result[0] is True
        assert result[1] is True
        assert sum(result) == 2

    def test_force_first_hop(self):
        H = 5
        customers = [_c(airborne=0)]
        result = solve(H, customers)
        assert result is not None
        assert result[0] is True
        assert sum(result) == 1

    def test_force_last_hop(self):
        H = 5
        customers = [_c(airborne=4)]
        result = solve(H, customers)
        assert result is not None
        assert result[4] is True
        assert sum(result) == 1

    def test_duplicate_airborne_request_idempotent(self):
        """Two customers both wanting the same hop airborne → only 1 airborne."""
        H = 3
        customers = [_c(airborne=1), _c(airborne=1)]
        result = solve(H, customers)
        assert result is not None
        assert result[1] is True
        assert sum(result) == 1

    def test_result_length_equals_h(self):
        H = 7
        customers = [_c(airborne=3)]
        result = solve(H, customers)
        assert result is not None
        assert len(result) == H


# ---------------------------------------------------------------------------
# NO ITINERARY cases
# ---------------------------------------------------------------------------

class TestNoItinerary:

    def test_direct_contradiction(self):
        """One customer wants hop 0 airborne, another wants it by-sea only."""
        H = 2
        customers = [
            _c(airborne=0),          # forces hop 0 airborne
            _c(by_sea=(0,)),         # only by-sea pref; loses it → no fallback
        ]
        assert solve(H, customers) is None

    def test_cascade_leads_to_contradiction(self):
        """
        A forces hop 0; C forces hop 1; B only had {0, 1} as by-sea
        and has no airborne pref.
        """
        H = 3
        customers = [
            _c(airborne=0),
            _c(by_sea=(0, 1)),       # loses both → no fallback
            _c(airborne=1),
        ]
        assert solve(H, customers) is None

    def test_all_by_sea_forced_airborne_no_fallback(self):
        H = 3
        customers = [
            _c(airborne=0),
            _c(airborne=1),
            _c(airborne=2),
            _c(by_sea=(0, 1, 2)),   # all three forced airborne, no fallback
        ]
        assert solve(H, customers) is None

    def test_customer_with_no_satisfiable_pref(self):
        """Customer has only airborne pref = None (empty) – pathological."""
        # Manually craft a Customer with no prefs at all
        broken = Customer(airborne_hop=None, by_sea_hops=[])
        assert solve(1, [broken]) is None

    def test_single_customer_empty_prefs_returns_none(self):
        c = Customer(airborne_hop=None, by_sea_hops=[])
        assert solve(5, [c]) is None

    def test_complex_three_way_cascade_contradiction(self):
        """
        Three separate customers force three hops; a fourth customer
        only had those three hops as by-sea with no fallback.
        """
        H = 4
        customers = [
            _c(airborne=0),
            _c(airborne=1),
            _c(airborne=2),
            _c(by_sea=(0, 1, 2)),   # all exhausted, no airborne pref
        ]
        assert solve(H, customers) is None


# ---------------------------------------------------------------------------
# Edge cases
# ---------------------------------------------------------------------------

class TestEdgeCases:

    def test_zero_customers(self):
        result = solve(5, [])
        assert result == [False] * 5   # all by-sea

    def test_h_equals_one(self):
        result = solve(1, [_c(airborne=0)])
        assert result == [True]

    def test_h_equals_one_by_sea(self):
        result = solve(1, [_c(by_sea=(0,))])
        assert result == [False]

    def test_large_h_sparse_customers(self):
        """250 customers each forcing a distinct hop – should return 250 airborne."""
        H   = 300
        n   = 250
        customers = [_c(airborne=i) for i in range(n)]
        result = solve(H, customers)
        assert result is not None
        assert sum(result) == n
        for i in range(n):
            assert result[i] is True
        for i in range(n, H):
            assert result[i] is False

    def test_h_zero_no_customers(self):
        result = solve(0, [])
        assert result == []

    def test_no_customers_all_false(self):
        result = solve(10, [])
        assert result == [False] * 10
        assert sum(result) == 0

    def test_result_is_list(self):
        result = solve(3, [])
        assert isinstance(result, list)

    def test_result_contains_booleans(self):
        result = solve(3, [_c(airborne=1)])
        assert result is not None
        assert all(isinstance(v, bool) for v in result)

    def test_many_customers_sharing_one_bysea_hop(self):
        """All 20 customers share the same by-sea hop — no airborne needed."""
        H = 3
        customers = [_c(by_sea=(1,)) for _ in range(20)]
        result = solve(H, customers)
        assert result is not None
        assert sum(result) == 0

    def test_single_customer_h_equals_one_airborne(self):
        result = solve(1, [_c(airborne=0)])
        assert result is not None
        assert result == [True]

