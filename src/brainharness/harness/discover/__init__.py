"""Discover: fills the brain from evidence.

Two ways exist. The mechanical baseline uses no model, and it is the number an agent has
to beat. The agent is the floor of the kit with one more tool, ``propose``.
"""

from .agent import DiscoverAgent, make_propose_tool
from .mechanical import discover_mechanical

__all__ = ["DiscoverAgent", "discover_mechanical", "make_propose_tool"]
