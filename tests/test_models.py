"""
Tests for aegean_tours.models — Customer class
==============================================

Covers:
  • Customer.__init__ with various iterable types for by_sea_hops
  • airborne_hop (None / integer / zero)
  • by_sea_hops stored as frozenset (immutable, deduplicates)
  • Customer.__repr__ format
"""

import pytest
from aegean_tours.models import Customer


# ---------------------------------------------------------------------------
# Customer.__init__
# ---------------------------------------------------------------------------

class TestCustomerInit:

    def test_airborne_hop_none(self):
        c = Customer(airborne_hop=None, by_sea_hops=[])
        assert c.airborne_hop is None

    def test_airborne_hop_positive_integer(self):
        c = Customer(airborne_hop=3, by_sea_hops=[])
        assert c.airborne_hop == 3

    def test_airborne_hop_zero(self):
        """hop index 0 is valid and distinct from None."""
        c = Customer(airborne_hop=0, by_sea_hops=[])
        assert c.airborne_hop == 0
        assert c.airborne_hop is not None

    def test_airborne_hop_large_index(self):
        c = Customer(airborne_hop=999, by_sea_hops=[])
        assert c.airborne_hop == 999

    # ------------------------------------------------------------------
    # by_sea_hops input types
    # ------------------------------------------------------------------

    def test_by_sea_hops_from_list(self):
        c = Customer(airborne_hop=None, by_sea_hops=[0, 1, 2])
        assert c.by_sea_hops == frozenset({0, 1, 2})

    def test_by_sea_hops_from_tuple(self):
        c = Customer(airborne_hop=None, by_sea_hops=(1, 2, 3))
        assert c.by_sea_hops == frozenset({1, 2, 3})

    def test_by_sea_hops_from_set(self):
        c = Customer(airborne_hop=None, by_sea_hops={4, 5})
        assert c.by_sea_hops == frozenset({4, 5})

    def test_by_sea_hops_from_frozenset(self):
        c = Customer(airborne_hop=None, by_sea_hops=frozenset({7, 8}))
        assert c.by_sea_hops == frozenset({7, 8})

    def test_by_sea_hops_from_generator(self):
        c = Customer(airborne_hop=None, by_sea_hops=(x for x in range(3)))
        assert c.by_sea_hops == frozenset({0, 1, 2})

    # ------------------------------------------------------------------
    # Stored type must be frozenset
    # ------------------------------------------------------------------

    def test_by_sea_hops_is_frozenset_type(self):
        c = Customer(airborne_hop=None, by_sea_hops=[0, 1])
        assert isinstance(c.by_sea_hops, frozenset)

    def test_by_sea_hops_is_immutable(self):
        c = Customer(airborne_hop=None, by_sea_hops=[0])
        with pytest.raises(AttributeError):
            c.by_sea_hops.add(99)  # type: ignore[attr-defined]

    # ------------------------------------------------------------------
    # Edge values
    # ------------------------------------------------------------------

    def test_empty_by_sea_hops(self):
        c = Customer(airborne_hop=None, by_sea_hops=[])
        assert c.by_sea_hops == frozenset()
        assert len(c.by_sea_hops) == 0

    def test_single_by_sea_hop(self):
        c = Customer(airborne_hop=None, by_sea_hops=[5])
        assert c.by_sea_hops == frozenset({5})
        assert len(c.by_sea_hops) == 1

    def test_by_sea_hops_deduplication(self):
        """frozenset silently removes duplicates from the input."""
        c = Customer(airborne_hop=None, by_sea_hops=[0, 0, 1, 1, 2])
        assert c.by_sea_hops == frozenset({0, 1, 2})
        assert len(c.by_sea_hops) == 3

    def test_combined_airborne_and_by_sea(self):
        c = Customer(airborne_hop=2, by_sea_hops=[0, 1])
        assert c.airborne_hop == 2
        assert c.by_sea_hops == frozenset({0, 1})

    def test_large_by_sea_hops(self):
        hops = list(range(100))
        c = Customer(airborne_hop=None, by_sea_hops=hops)
        assert c.by_sea_hops == frozenset(range(100))
        assert len(c.by_sea_hops) == 100

    def test_no_shared_state_between_instances(self):
        c1 = Customer(airborne_hop=None, by_sea_hops=[0])
        c2 = Customer(airborne_hop=None, by_sea_hops=[1])
        assert c1.by_sea_hops != c2.by_sea_hops


# ---------------------------------------------------------------------------
# Customer.__repr__
# ---------------------------------------------------------------------------

class TestCustomerRepr:

    def test_repr_returns_string(self):
        c = Customer(airborne_hop=0, by_sea_hops=[])
        assert isinstance(repr(c), str)

    def test_repr_contains_class_name(self):
        c = Customer(airborne_hop=0, by_sea_hops=[])
        assert "Customer" in repr(c)

    def test_repr_contains_airborne_hop_value(self):
        c = Customer(airborne_hop=5, by_sea_hops=[])
        assert "airborne_hop=5" in repr(c)

    def test_repr_contains_none_for_airborne_hop(self):
        c = Customer(airborne_hop=None, by_sea_hops=[1])
        assert "airborne_hop=None" in repr(c)

    def test_repr_contains_by_sea_hops_key(self):
        c = Customer(airborne_hop=None, by_sea_hops=[2, 3])
        assert "by_sea_hops=" in repr(c)

    def test_repr_empty_customer(self):
        c = Customer(airborne_hop=None, by_sea_hops=[])
        r = repr(c)
        assert "Customer" in r
        assert "None" in r

    def test_repr_full_customer(self):
        c = Customer(airborne_hop=1, by_sea_hops=[0, 2])
        r = repr(c)
        assert "Customer" in r
        assert "airborne_hop=1" in r
        assert "by_sea_hops=" in r

    def test_repr_zero_airborne_hop(self):
        """airborne_hop=0 must appear as '0', not falsy/None."""
        c = Customer(airborne_hop=0, by_sea_hops=[])
        assert "airborne_hop=0" in repr(c)

    def test_repr_is_reproducible(self):
        c = Customer(airborne_hop=3, by_sea_hops=[1, 2])
        assert repr(c) == repr(c)

