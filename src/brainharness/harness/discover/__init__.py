"""Discover: fills the brain from evidence.

Only the mechanical baseline exists so far. It uses no model, and it is the number any
later Discover agent has to beat.
"""

from .mechanical import discover_mechanical

__all__ = ["discover_mechanical"]
