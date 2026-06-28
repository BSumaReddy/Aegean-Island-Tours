"""
Tests for aegean_tours.formatter
=================================

Covers:
  • Exact output strings (spec example, all-by-sea, all-airborne)
  • Single-hop edge cases
  • H=0 empty itinerary
  • Length mismatch raises ValueError
  • Separator, hop-index ordering, and large H
"""

import pytest
from aegean_tours.formatter import format_itinerary


class TestFormatItinerary:

    # ------------------------------------------------------------------
    # Original tests
    # ------------------------------------------------------------------

    def test_spec_example_output(self):
        hops = [False, False, True, False, False, False]
        out  = format_itinerary(6, hops)
        assert out == "0 by-sea, 1 by-sea, 2 airborne, 3 by-sea, 4 by-sea, 5 by-sea"

    def test_all_by_sea(self):
        assert format_itinerary(3, [False, False, False]) == (
            "0 by-sea, 1 by-sea, 2 by-sea"
        )

    def test_all_airborne(self):
        assert format_itinerary(3, [True, True, True]) == (
            "0 airborne, 1 airborne, 2 airborne"
        )

    def test_single_hop_airborne(self):
        assert format_itinerary(1, [True])  == "0 airborne"

    def test_single_hop_by_sea(self):
        assert format_itinerary(1, [False]) == "0 by-sea"

    def test_length_mismatch_raises(self):
        with pytest.raises(ValueError, match="does not match"):
            format_itinerary(5, [True, False])

    def test_separator_is_comma_space(self):
        result = format_itinerary(2, [True, False])
        assert ", " in result
        parts = result.split(", ")
        assert len(parts) == 2

    # ------------------------------------------------------------------
    # Additional tests
    # ------------------------------------------------------------------

    def test_empty_hops_h_zero(self):
        """H=0 means no hops → empty string."""
        assert format_itinerary(0, []) == ""

    def test_alternating_airborne_by_sea(self):
        result = format_itinerary(4, [True, False, True, False])
        assert result == "0 airborne, 1 by-sea, 2 airborne, 3 by-sea"

    def test_first_pair_has_index_zero(self):
        result = format_itinerary(3, [True, False, False])
        assert result.startswith("0 airborne")

    def test_last_pair_index_is_h_minus_one(self):
        result = format_itinerary(4, [False, False, False, True])
        assert result.endswith("3 airborne")

    def test_two_hops_both_by_sea(self):
        assert format_itinerary(2, [False, False]) == "0 by-sea, 1 by-sea"

    def test_two_hops_both_airborne(self):
        assert format_itinerary(2, [True, True]) == "0 airborne, 1 airborne"

    def test_large_h_all_by_sea(self):
        H = 100
        result = format_itinerary(H, [False] * H)
        parts = result.split(", ")
        assert len(parts) == H
        assert parts[0]  == "0 by-sea"
        assert parts[99] == "99 by-sea"

    def test_large_h_all_airborne(self):
        H = 50
        result = format_itinerary(H, [True] * H)
        parts = result.split(", ")
        assert len(parts) == H
        assert parts[0]  == "0 airborne"
        assert parts[-1] == "49 airborne"

    def test_hop_indices_are_sequential(self):
        H = 5
        result = format_itinerary(H, [False] * H)
        for i, part in enumerate(result.split(", ")):
            assert part.startswith(str(i)), f"Part {i!r} should start with '{i}'"

    def test_no_trailing_comma_or_space(self):
        result = format_itinerary(3, [False, False, False])
        assert not result.endswith(",")
        assert not result.endswith(", ")

    def test_returns_string_type(self):
        assert isinstance(format_itinerary(2, [True, False]), str)

    def test_mismatch_too_few_hops_raises(self):
        with pytest.raises(ValueError):
            format_itinerary(3, [])

    def test_mismatch_too_many_hops_raises(self):
        with pytest.raises(ValueError):
            format_itinerary(2, [True, False, True])

