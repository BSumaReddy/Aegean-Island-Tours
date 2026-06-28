"""
Tests for aegean_tours.formatter
"""

import pytest
from aegean_tours.formatter import format_itinerary


class TestFormatItinerary:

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

