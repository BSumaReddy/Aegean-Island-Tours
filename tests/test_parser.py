"""
Tests for aegean_tours.parser
"""

import io
import pytest
from aegean_tours.parser import parse_input
from aegean_tours.models import Customer


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _src(text: str) -> io.StringIO:
    """Wrap a multi-line string as a readable stream."""
    return io.StringIO(text)


# ---------------------------------------------------------------------------
# Happy-path tests
# ---------------------------------------------------------------------------

class TestParseInputValid:

    def test_spec_example(self):
        raw = (
            "6\n"
            "4\n"
            "0 by-sea, 2 by-sea, 3 by-sea\n"
            "0 by-sea, 5 airborne\n"
            "0 airborne, 5 by-sea\n"
            "2 airborne\n"
        )
        H, customers = parse_input(_src(raw))

        assert H == 6
        assert len(customers) == 4

        # Customer 0: only by-sea prefs
        assert customers[0].airborne_hop is None
        assert customers[0].by_sea_hops == frozenset({0, 2, 3})

        # Customer 1: mixed
        assert customers[1].airborne_hop == 5
        assert customers[1].by_sea_hops == frozenset({0})

        # Customer 2: mixed (airborne first)
        assert customers[2].airborne_hop == 0
        assert customers[2].by_sea_hops == frozenset({5})

        # Customer 3: only airborne
        assert customers[3].airborne_hop == 2
        assert customers[3].by_sea_hops == frozenset()

    def test_single_customer_by_sea_only(self):
        raw = "3\n1\n0 by-sea, 1 by-sea, 2 by-sea\n"
        H, customers = parse_input(_src(raw))
        assert H == 3
        assert len(customers) == 1
        assert customers[0].airborne_hop is None
        assert customers[0].by_sea_hops == frozenset({0, 1, 2})

    def test_single_customer_airborne_only(self):
        raw = "3\n1\n1 airborne\n"
        H, customers = parse_input(_src(raw))
        assert customers[0].airborne_hop == 1
        assert customers[0].by_sea_hops == frozenset()

    def test_blank_lines_are_ignored(self):
        raw = "\n6\n\n4\n0 by-sea\n1 airborne\n2 by-sea\n3 airborne\n"
        H, customers = parse_input(_src(raw))
        assert H == 6
        assert len(customers) == 4


# ---------------------------------------------------------------------------
# Error-path tests
# ---------------------------------------------------------------------------

class TestParseInputInvalid:

    def test_too_few_lines(self):
        with pytest.raises(ValueError, match="at least two lines"):
            parse_input(_src("6\n"))

    def test_missing_customer_lines(self):
        with pytest.raises(ValueError, match="Expected 3 customer"):
            parse_input(_src("4\n3\n0 by-sea\n"))

    def test_bad_transport_keyword(self):
        with pytest.raises(ValueError, match="unknown transport"):
            parse_input(_src("2\n1\n0 helicopter\n"))

    def test_malformed_token_no_space(self):
        with pytest.raises(ValueError, match="malformed"):
            parse_input(_src("2\n1\nairborne\n"))

