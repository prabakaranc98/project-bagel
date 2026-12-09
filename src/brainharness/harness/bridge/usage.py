"""Seeing how the semantic layer was used in a run.

The semantic tools write their own steps to the trace. Raw SQL does not pass through
them, so one piece of middleware watches the ``sql`` tool and notes which of the model's
tables each query read. With both, every run can be asked the same question, whether or
not the agent was given the layer: which datasets, fields and metrics did the answer rest on,
and did it come through the layer or around it?
"""

from __future__ import annotations

import re
from collections import Counter

from langchain.agents.middleware import AgentMiddleware
from ossie import OssieSemanticModel

from ..trace import TraceRecorder


def tables_read(model: OssieSemanticModel, query: str) -> tuple[list[str], list[str]]:
    """The datasets a SQL text names, and their fields that it names.

    This reads the text, not a parse of it. A dataset counts when its table name appears
    as a word; a field counts when its name appears as a word and its dataset was read.
    """
    text = query.lower()
    datasets, fields = [], []
    from ...brain.semantic import _view_sql, view_name

    for d in model.datasets:
        table = (view_name(d) if _view_sql(d) else d.source.split(".")[-1]).lower()
        if not re.search(rf"\b{re.escape(table)}\b", text):
            continue
        datasets.append(d.name)
        fields += [f"{d.name}.{f.name}" for f in d.fields or []
                   if re.search(rf"\b{re.escape(f.name.lower())}\b", text)]
    return datasets, fields


class ActivationMiddleware(AgentMiddleware):
    """Notes, for each raw ``sql`` call, what it read. It changes nothing the agent sees."""

    def __init__(self, model: OssieSemanticModel, trace: TraceRecorder | None = None):
        super().__init__()
        self.model = model
        self.trace = trace
        from ...brain.semantic import derived_datasets

        self.derived = set(derived_datasets(model))

    def wrap_tool_call(self, request, handler):
        result = handler(request)
        call = request.tool_call
        if self.trace and call["name"] == "sql":
            datasets, fields = tables_read(self.model, str(call["args"].get("query", "")))
            own = [d for d in datasets if d in self.derived]
            ok = getattr(result, "status", "success") != "error"
            self.trace.step("brain", "sql", action="raw_sql", datasets=datasets, fields=fields, layer_datasets=own, ok=ok)
        return result


def usage(steps: list[dict]) -> dict:
    """What a run did with the semantic layer, from its trace."""
    brain = [s for s in steps if s.get("kind") == "brain" and s.get("action") in
             ("describe", "query", "compile", "refused", "failed", "raw_sql")]
    actions = Counter(s["action"] for s in brain)
    through = [s for s in brain if s["action"] in ("query", "compile")]
    around = [s for s in brain if s["action"] == "raw_sql"]

    def names(steps_, key):
        return sorted({name for s in steps_ for name in s.get(key, [])})

    return {
        "described": actions["describe"],
        "compiled_queries": actions["query"],
        "compiled_sql": actions["compile"],  # SQL handed to an agent that writes code
        "compiled_refused": actions["refused"] + actions["failed"],
        "raw_sql": actions["raw_sql"],
        # raw SQL that reads a dataset the layer itself defines: the agent is using the layer's code
        "raw_sql_on_layer": sum(1 for s in around if s.get("layer_datasets") and s.get("ok", True)),
        "datasets": names(brain, "datasets"),
        "metrics": names(through, "metrics"),
        "joins": names(through, "joins"),
        "fields_through_layer": names(through, "fields"),
        "fields_in_raw_sql": names(around, "fields"),
    }
