"""The lean agent kit: what every agent we build has, and nothing more.

    prompt      a short description of where the agent is (one file per agent)
    sql         one way to act on a database, read-only
    meter       what has been used and what is left, shown after each tool result
    limits      model calls, tool calls, time, money
    trace       every model call and tool call, written by one piece of middleware

See DESIGN.md section 18.
"""

from .agent import build_agent, run_agent, surfaces, tool_version, version_of
from .meter import Limits, Meter
from .middleware import KitMiddleware
from .scripted import ScriptedChatModel, call, say
from .tools import make_sql_tool

__all__ = [
    "KitMiddleware",
    "Limits",
    "Meter",
    "ScriptedChatModel",
    "build_agent",
    "call",
    "make_sql_tool",
    "run_agent",
    "say",
    "surfaces",
    "tool_version",
    "version_of",
]
