"""The brain: typed statements, their store, and their checks.

This package must not import anything from ``brainharness.harness``. A check that needs
data is given a query function by the caller.
"""

from .checks import CheckResult, apply_check, check_all, next_status, run_check, save_checked
from .schema import SCHEMA_VERSION, Evidence, Statement, StatementType, Status
from .store import Brain, BrainError

__all__ = [
    "SCHEMA_VERSION",
    "Brain",
    "BrainError",
    "CheckResult",
    "Evidence",
    "Statement",
    "StatementType",
    "Status",
    "apply_check",
    "check_all",
    "next_status",
    "run_check",
    "save_checked",
]
