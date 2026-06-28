"""
Tests for aegean_tours.parser
==============================

Covers:
  • parse_input — valid inputs (spec example, boundary values, blank lines)
  • parse_file  — file I/O wrapper
  • Invalid header (H / C out-of-range, non-integer, missing lines)
  • Invalid customer lines (bad transport, out-of-range hop, duplicates)
"""

import io
import pytest
from aegean_tours.parser import parse_input, parse_file


def _src(text: str) -> io.StringIO:
    return io.StringIO(text)


# ---------------------------------------------------------------------------
# Happy-path
# ---------------------------------------------------------------------------

class TestParseInputValid:

    def test_spec_example(self):
        raw = "6\n4\n0 by-sea, 2 by-sea, 3 by-sea\n0 by-sea, 5 airborne\n0 airborne, 5 by-sea\n2 airborne\n"
        H, customers = parse_input(_src(raw))
        assert H == 6
        assert len(customers) == 4
        assert customers[0].airborne_hop is None
        assert customers[0].by_sea_hops == frozenset({0, 2, 3})
        assert customers[1].airborne_hop == 5
        assert customers[1].by_sea_hops == frozenset({0})
        assert customers[2].airborne_hop == 0
        assert customers[2].by_sea_hops == frozenset({5})
        assert customers[3].airborne_hop == 2
        assert customers[3].by_sea_hops == frozenset()

    def test_single_customer_by_sea_only(self):
        H, customers = parse_input(_src("3\n1\n0 by-sea, 1 by-sea, 2 by-sea\n"))
        assert H == 3
        assert customers[0].airborne_hop is None
        assert customers[0].by_sea_hops == frozenset({0, 1, 2})

    def test_single_customer_airborne_only(self):
        _, customers = parse_input(_src("3\n1\n1 airborne\n"))
        assert customers[0].airborne_hop == 1
        assert customers[0].by_sea_hops == frozenset()

    def test_zero_customers(self):
        H, customers = parse_input(_src("5\n0\n"))
        assert H == 5
        assert customers == []

    def test_blank_lines_are_ignored(self):
        raw = "\n6\n\n4\n0 by-sea\n1 airborne\n2 by-sea\n3 airborne\n"
        H, customers = parse_input(_src(raw))
        assert H == 6
        assert len(customers) == 4

    def test_parse_file(self, tmp_path):
        f = tmp_path / "input.txt"
        f.write_text("3\n1\n0 by-sea\n")
        H, customers = parse_file(str(f))
        assert H == 3
        assert customers[0].by_sea_hops == frozenset({0})

    def test_max_customers_250(self):
        lines = ["10", "250"] + ["0 by-sea"] * 250
        _, customers = parse_input(_src("\n".join(lines)))
        assert len(customers) == 250

    def test_h_zero_no_customers(self):
        H, customers = parse_input(_src("0\n0\n"))
        assert H == 0
        assert customers == []

    # ------------------------------------------------------------------
    # Additional valid tests
    # ------------------------------------------------------------------

    def test_customer_with_both_airborne_and_bysea(self):
        H, customers = parse_input(_src("5\n1\n0 airborne, 3 by-sea\n"))
        assert customers[0].airborne_hop == 0
        assert customers[0].by_sea_hops == frozenset({3})

    def test_multiple_customers_parsed_in_order(self):
        raw = "4\n3\n0 by-sea\n1 airborne\n2 by-sea\n"
        H, customers = parse_input(_src(raw))
        assert H == 4
        assert len(customers) == 3
        assert customers[0].by_sea_hops == frozenset({0})
        assert customers[1].airborne_hop == 1
        assert customers[2].by_sea_hops == frozenset({2})

    def test_h_large_value(self):
        H, customers = parse_input(_src("1000\n0\n"))
        assert H == 1000
        assert customers == []

    def test_hop_at_boundary_zero(self):
        _, customers = parse_input(_src("5\n1\n0 by-sea\n"))
        assert 0 in customers[0].by_sea_hops

    def test_hop_at_boundary_h_minus_one(self):
        _, customers = parse_input(_src("5\n1\n4 airborne\n"))
        assert customers[0].airborne_hop == 4

    def test_parse_file_not_found_raises(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            parse_file(str(tmp_path / "missing.txt"))

    def test_customer_count_matches_c(self):
        raw = "3\n2\n0 by-sea\n1 airborne\n"
        _, customers = parse_input(_src(raw))
        assert len(customers) == 2

    def test_extra_lines_after_customers_are_ignored(self):
        """Lines beyond the C-th customer line are silently ignored."""
        raw = "3\n1\n0 by-sea\nextra ignored line\n"
        _, customers = parse_input(_src(raw))
        assert len(customers) == 1

    def test_c_zero_explicit_returns_empty_list(self):
        H, customers = parse_input(_src("10\n0\n"))
        assert customers == []
        assert H == 10


# ---------------------------------------------------------------------------
# Invalid header — H and C errors
# ---------------------------------------------------------------------------

class TestParseInputInvalidHeader:

    def test_too_few_lines(self):
        with pytest.raises(ValueError, match="at least two lines"):
            parse_input(_src("6\n"))

    def test_h_not_integer(self):
        with pytest.raises(ValueError, match="Expected integer"):
            parse_input(_src("abc\n1\n0 by-sea\n"))

    def test_c_not_integer(self):
        with pytest.raises(ValueError, match="Expected integer"):
            parse_input(_src("3\nxyz\n"))

    def test_h_negative(self):
        with pytest.raises(ValueError, match="H must be >= 0"):
            parse_input(_src("-1\n0\n"))

    def test_c_negative(self):
        with pytest.raises(ValueError, match="C must be >= 0"):
            parse_input(_src("3\n-1\n"))

    def test_c_exceeds_250(self):
        with pytest.raises(ValueError, match="spec limit"):
            parse_input(_src("3\n251\n"))

    def test_missing_customer_lines(self):
        with pytest.raises(ValueError, match="Expected 3 customer"):
            parse_input(_src("4\n3\n0 by-sea\n"))

    # ------------------------------------------------------------------
    # Additional invalid header tests
    # ------------------------------------------------------------------

    def test_empty_input_raises(self):
        with pytest.raises(ValueError, match="at least two lines"):
            parse_input(_src(""))

    def test_only_blank_lines_raises(self):
        with pytest.raises(ValueError, match="at least two lines"):
            parse_input(_src("\n\n\n"))

    def test_h_float_raises(self):
        with pytest.raises(ValueError, match="Expected integer"):
            parse_input(_src("3.5\n0\n"))

    def test_c_float_raises(self):
        with pytest.raises(ValueError, match="Expected integer"):
            parse_input(_src("3\n1.5\n0 by-sea\n"))

    def test_c_exactly_250_accepted(self):
        lines = ["10", "250"] + ["0 by-sea"] * 250
        _, customers = parse_input(_src("\n".join(lines)))
        assert len(customers) == 250

    def test_c_exactly_251_rejected(self):
        with pytest.raises(ValueError, match="spec limit"):
            parse_input(_src("10\n251\n"))


# ---------------------------------------------------------------------------
# Invalid customer lines
# ---------------------------------------------------------------------------

class TestParseInputInvalidCustomer:

    def test_bad_transport_keyword(self):
        with pytest.raises(ValueError, match="unknown transport"):
            parse_input(_src("2\n1\n0 helicopter\n"))

    def test_malformed_token_no_space(self):
        with pytest.raises(ValueError, match="malformed"):
            parse_input(_src("2\n1\nairborne\n"))

    def test_hop_out_of_range_high(self):
        with pytest.raises(ValueError, match="out of range"):
            parse_input(_src("3\n1\n99 by-sea\n"))

    def test_hop_out_of_range_negative(self):
        with pytest.raises(ValueError, match="out of range"):
            parse_input(_src("3\n1\n-1 by-sea\n"))

    def test_duplicate_pair(self):
        with pytest.raises(ValueError, match="duplicate pair"):
            parse_input(_src("3\n1\n0 by-sea, 0 by-sea\n"))

    def test_two_airborne_prefs(self):
        with pytest.raises(ValueError, match="more than one airborne"):
            parse_input(_src("3\n1\n0 airborne, 1 airborne\n"))

    # ------------------------------------------------------------------
    # Additional invalid customer tests
    # ------------------------------------------------------------------

    def test_hop_not_integer_in_customer_line(self):
        with pytest.raises(ValueError, match="Expected integer"):
            parse_input(_src("3\n1\nabc by-sea\n"))

    def test_bad_transport_fly(self):
        with pytest.raises(ValueError, match="unknown transport"):
            parse_input(_src("3\n1\n0 fly\n"))

    def test_hop_equal_to_h_is_out_of_range(self):
        """hop == H is invalid; valid range is 0 … H-1."""
        with pytest.raises(ValueError, match="out of range"):
            parse_input(_src("3\n1\n3 by-sea\n"))

    def test_bad_transport_uppercase(self):
        with pytest.raises(ValueError, match="unknown transport"):
            parse_input(_src("3\n1\n0 AIRBORNE\n"))

