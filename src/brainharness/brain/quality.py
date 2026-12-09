"""How fully a semantic layer uses what Apache Ossie offers: a checklist from the specification.

Validity is the floor; Ossie's own validator decides it. This module measures what a valid layer
leaves out, from the schema at our pinned commit (core-spec/ossie-schema.json): descriptions,
keys, datatypes, time dimensions, aggregation hints in extended_metadata, notes for agents in
ai_context, joins with a cardinality, metrics, and whether meaning stays in the portable core.
Each item is a share between 0 and 1 over the parts it applies to. It reads a document; it holds
no connection.
"""

from __future__ import annotations

from dataclasses import dataclass

TIME_TYPES = {"Date", "DateTime", "DateTimeTz", "Time"}
NUMBER_TYPES = {"Integer", "Decimal", "Float"}


@dataclass(frozen=True)
class Item:
    name: str
    has: int
    of: int

    @property
    def share(self) -> float | None:
        return self.has / self.of if self.of else None


def _context(node: dict) -> bool:
    c = node.get("ai_context")
    if isinstance(c, str):
        return bool(c.strip())
    return isinstance(c, dict) and any(c.get(k) for k in ("instructions", "synonyms", "examples"))


def checklist(doc: dict) -> list[Item]:
    """The share of each part of the layer that carries what Ossie offers for it."""
    datasets = doc.get("datasets") or []
    fields = [(d, f) for d in datasets for f in d.get("fields") or []]
    metrics = [m for d in datasets for m in d.get("metrics") or []] + list(doc.get("metrics") or [])
    rels = doc.get("relationships") or []
    keys = {(d["name"], k) for d in datasets for k in d.get("primary_key") or []}
    times = [(d, f) for d, f in fields if f.get("datatype") in TIME_TYPES]
    measures = [(d, f) for d, f in fields if f.get("datatype") in NUMBER_TYPES and (d["name"], f["name"]) not in keys]
    extensions = int(bool(doc.get("nonportable_extensions"))) + sum(bool(d.get("nonportable_extensions")) for d in datasets)
    return [
        Item("model described", int(bool(doc.get("description"))), 1),
        Item("model has notes for agents", int(_context(doc)), 1),
        Item("datasets described", sum(bool(d.get("description")) for d in datasets), len(datasets)),
        Item("datasets with a key", sum(bool(d.get("primary_key")) for d in datasets), len(datasets)),
        Item("datasets with notes", sum(_context(d) for d in datasets), len(datasets)),
        Item("fields described", sum(bool(f.get("description")) for _, f in fields), len(fields)),
        Item("fields typed", sum(bool(f.get("datatype")) for _, f in fields), len(fields)),
        Item("time fields marked is_time", sum(bool((f.get("dimension") or {}).get("is_time")) for _, f in times), len(times)),
        Item("measures with an aggregation hint", sum(bool((f.get("extended_metadata") or {}).get("default_aggregation"))
                                                      for _, f in measures), len(measures)),
        Item("fields with notes", sum(_context(f) for _, f in fields), len(fields)),
        Item("metrics described", sum(bool(m.get("description")) for m in metrics), len(metrics)),
        Item("joins with a cardinality", sum(bool(r.get("cardinality")) for r in rels), len(rels)),
        Item("meaning in the portable core", int(extensions == 0), 1),
    ]


def counts(doc: dict) -> dict[str, int]:
    """What the layer holds, in numbers."""
    datasets = doc.get("datasets") or []
    return {"datasets": len(datasets), "fields": sum(len(d.get("fields") or []) for d in datasets),
            "metrics": sum(len(d.get("metrics") or []) for d in datasets) + len(doc.get("metrics") or []),
            "joins": len(doc.get("relationships") or [])}


def score(doc: dict) -> float:
    """The mean share over the items that apply. One number to track a builder's changes; read the items for why."""
    shares = [i.share for i in checklist(doc) if i.share is not None]
    return sum(shares) / len(shares) if shares else 0.0
