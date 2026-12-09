"""Learning from batches: an improver that edits the layer from a scored batch's traces, and
a loop that measures each batch before it is learned from. See DESIGN.md section 21 and
alpha A14."""

from .improver import BatchRun, LayerEditor, batch_summary, improve, run_detail
from .loop import benchmark_tasks, evaluate, plan, run_batch, train, verdict

__all__ = ["BatchRun", "LayerEditor", "batch_summary", "benchmark_tasks", "evaluate", "improve", "plan",
           "run_batch", "run_detail", "train", "verdict"]
