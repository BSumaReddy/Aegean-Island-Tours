#!/usr/bin/env python3
"""
main.py — Aegean Island Tours launcher.

Delegates all logic to aegean_tours.cli.

Usage:
    python3 main.py input.txt      # text file
    python3 main.py < input.txt    # stdin
    python3 main.py                # runs built-in spec example (PyCharm)
"""

from aegean_tours.cli import main

if __name__ == "__main__":
    main()
