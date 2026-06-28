"""
Tests for aegean_tours.cli — main() entry point & _write_output helper
=======================================================================

Covers:
  • _write_output  : writes to stdout and output.txt
  • main() Mode 1  : file argument
  • main() Mode 2  : piped stdin
  • main() Mode 3  : built-in example (no arg, no stdin)
  • Error paths    : file not found, invalid input, no itinerary
"""

import io
import sys
import pytest
from unittest.mock import patch

from aegean_tours.cli import main, _write_output


# ---------------------------------------------------------------------------
# _write_output helper
# ---------------------------------------------------------------------------

class TestWriteOutput:

    def test_prints_result_to_stdout(self, capsys, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        _write_output("0 by-sea, 1 airborne")
        out = capsys.readouterr().out
        assert "0 by-sea, 1 airborne" in out

    def test_writes_output_txt_file(self, tmp_path, monkeypatch, capsys):
        monkeypatch.chdir(tmp_path)
        _write_output("0 airborne")
        out_file = tmp_path / "output.txt"
        assert out_file.exists()
        assert "0 airborne" in out_file.read_text()

    def test_output_txt_ends_with_newline(self, tmp_path, monkeypatch, capsys):
        monkeypatch.chdir(tmp_path)
        _write_output("0 by-sea")
        content = (tmp_path / "output.txt").read_text()
        assert content.endswith("\n")

    def test_write_no_itinerary_string(self, tmp_path, monkeypatch, capsys):
        monkeypatch.chdir(tmp_path)
        _write_output("NO ITINERARY")
        out = capsys.readouterr().out
        assert "NO ITINERARY" in out
        assert "NO ITINERARY" in (tmp_path / "output.txt").read_text()

    def test_output_txt_overwritten_each_call(self, tmp_path, monkeypatch, capsys):
        monkeypatch.chdir(tmp_path)
        _write_output("first")
        _write_output("second")
        content = (tmp_path / "output.txt").read_text()
        assert "second" in content
        assert "first" not in content   # file opened with mode="w"


# ---------------------------------------------------------------------------
# Mode 3 — built-in spec example (no argv, no stdin)
# ---------------------------------------------------------------------------

class TestMainBuiltinExample:

    def _run_builtin(self, monkeypatch, tmp_path, capsys):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(sys, "argv", ["main.py"])
        with patch("aegean_tours.cli.select.select", return_value=([], [], [])):
            main()
        return capsys.readouterr().out

    def test_produces_output(self, capsys, tmp_path, monkeypatch):
        out = self._run_builtin(monkeypatch, tmp_path, capsys)
        assert out.strip() != ""

    def test_hop_2_is_airborne(self, capsys, tmp_path, monkeypatch):
        """Spec mandates exactly hop 2 airborne for the built-in example."""
        out = self._run_builtin(monkeypatch, tmp_path, capsys)
        assert "2 airborne" in out

    def test_hop_0_is_by_sea(self, capsys, tmp_path, monkeypatch):
        out = self._run_builtin(monkeypatch, tmp_path, capsys)
        assert "0 by-sea" in out

    def test_writes_output_file(self, capsys, tmp_path, monkeypatch):
        self._run_builtin(monkeypatch, tmp_path, capsys)
        assert (tmp_path / "output.txt").exists()

    def test_exactly_one_airborne_hop(self, capsys, tmp_path, monkeypatch):
        out = self._run_builtin(monkeypatch, tmp_path, capsys).strip()
        parts = out.split(", ")
        airborne_count = sum(1 for p in parts if p.endswith("airborne"))
        assert airborne_count == 1


# ---------------------------------------------------------------------------
# Mode 1 — file argument
# ---------------------------------------------------------------------------

class TestMainFileMode:

    def test_reads_valid_file(self, tmp_path, monkeypatch, capsys):
        inp = tmp_path / "input.txt"
        inp.write_text("3\n1\n0 by-sea, 1 by-sea\n")
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(sys, "argv", ["main.py", str(inp)])
        main()
        assert "by-sea" in capsys.readouterr().out

    def test_spec_example_via_file(self, tmp_path, monkeypatch, capsys):
        inp = tmp_path / "spec.txt"
        inp.write_text(
            "6\n4\n"
            "0 by-sea, 2 by-sea, 3 by-sea\n"
            "0 by-sea, 5 airborne\n"
            "0 airborne, 5 by-sea\n"
            "2 airborne\n"
        )
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(sys, "argv", ["main.py", str(inp)])
        main()
        out = capsys.readouterr().out
        assert "0 by-sea" in out
        assert "2 airborne" in out

    def test_no_itinerary_printed_when_unsatisfiable(self, tmp_path, monkeypatch, capsys):
        inp = tmp_path / "conflict.txt"
        # customer 0 forces hop 0 airborne; customer 1 only wants hop 0 by-sea
        inp.write_text("1\n2\n0 airborne\n0 by-sea\n")
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(sys, "argv", ["main.py", str(inp)])
        main()
        assert "NO ITINERARY" in capsys.readouterr().out

    def test_file_not_found_exits_nonzero(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(sys, "argv", ["main.py", str(tmp_path / "ghost.txt")])
        with pytest.raises(SystemExit) as exc:
            main()
        assert exc.value.code != 0

    def test_invalid_file_content_exits(self, tmp_path, monkeypatch):
        inp = tmp_path / "bad.txt"
        inp.write_text("not_a_number\n1\n0 by-sea\n")
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(sys, "argv", ["main.py", str(inp)])
        with pytest.raises(SystemExit):
            main()

    def test_zero_customers_file(self, tmp_path, monkeypatch, capsys):
        inp = tmp_path / "zero.txt"
        inp.write_text("4\n0\n")
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(sys, "argv", ["main.py", str(inp)])
        main()
        out = capsys.readouterr().out
        # 4 hops, all by-sea
        assert "0 by-sea" in out
        assert "3 by-sea" in out

    def test_output_file_created_alongside_stdout(self, tmp_path, monkeypatch, capsys):
        inp = tmp_path / "input.txt"
        inp.write_text("2\n1\n0 by-sea\n")
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(sys, "argv", ["main.py", str(inp)])
        main()
        assert (tmp_path / "output.txt").exists()


# ---------------------------------------------------------------------------
# Mode 2 — piped stdin
# ---------------------------------------------------------------------------

class TestMainStdinMode:

    def _run_stdin(self, text, monkeypatch, tmp_path, capsys):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(sys, "argv", ["main.py"])
        fake_stdin = io.StringIO(text)
        monkeypatch.setattr(sys, "stdin", fake_stdin)
        with patch("aegean_tours.cli.select.select", return_value=([fake_stdin], [], [])):
            main()
        return capsys.readouterr().out

    def test_reads_simple_bysea_from_stdin(self, tmp_path, monkeypatch, capsys):
        out = self._run_stdin("3\n1\n0 by-sea\n", monkeypatch, tmp_path, capsys)
        assert "by-sea" in out

    def test_reads_airborne_from_stdin(self, tmp_path, monkeypatch, capsys):
        out = self._run_stdin("2\n1\n0 airborne\n", monkeypatch, tmp_path, capsys)
        assert "0 airborne" in out

    def test_stdin_no_itinerary(self, tmp_path, monkeypatch, capsys):
        out = self._run_stdin("1\n2\n0 airborne\n0 by-sea\n", monkeypatch, tmp_path, capsys)
        assert "NO ITINERARY" in out

    def test_stdin_invalid_exits(self, tmp_path, monkeypatch, capsys):
        monkeypatch.chdir(tmp_path)
        monkeypatch.setattr(sys, "argv", ["main.py"])
        fake_stdin = io.StringIO("bad_h\n1\n0 by-sea\n")
        monkeypatch.setattr(sys, "stdin", fake_stdin)
        with patch("aegean_tours.cli.select.select", return_value=([fake_stdin], [], [])):
            with pytest.raises(SystemExit):
                main()

    def test_stdin_spec_example(self, tmp_path, monkeypatch, capsys):
        raw = (
            "6\n4\n"
            "0 by-sea, 2 by-sea, 3 by-sea\n"
            "0 by-sea, 5 airborne\n"
            "0 airborne, 5 by-sea\n"
            "2 airborne\n"
        )
        out = self._run_stdin(raw, monkeypatch, tmp_path, capsys)
        assert "2 airborne" in out
        assert "0 by-sea" in out

