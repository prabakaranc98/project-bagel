"""Brain harness.

Two components, kept apart on purpose:

- ``brainharness.brain``: the brain. It holds statements and runs their checks. It never
  connects to an organization and never takes an action.
- ``brainharness.harness``: the harness. It connects to environments and does the work.

``brainharness.workbench`` holds our own synthetic environments, kept apart from benchmarks.
"""

__version__ = "0.0.1"
