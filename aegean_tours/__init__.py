"""
aegean_tours
============
Package for the Aegean Island Tour itinerary optimiser.

Public API
----------
>>> from aegean_tours import parse_input, solve, format_itinerary
"""

from aegean_tours.models import Customer
from aegean_tours.parser import parse_input
from aegean_tours.solver import solve
from aegean_tours.formatter import format_itinerary
from aegean_tours.cli import main

__all__ = ["Customer", "parse_input", "solve", "format_itinerary", "main"]
__version__ = "1.0.0"

