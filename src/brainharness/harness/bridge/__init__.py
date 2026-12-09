"""The semantic bridge: how a model reads, queries and uses a semantic layer.

    outline             the map of the model, put in the first message (brain.semantic)
    semantic_describe   read named parts of the model
    semantic_query      name metrics, dimensions and filters; code writes and runs the SQL
    semantic_compile    the same SQL, handed back, for an agent that writes code
    views               each dataset the layer defines as a query, named for raw SQL
    ActivationMiddleware, usage   which parts of the model each run touched
    dbt_yaml.emit       the layer written as dbt semantic models and metrics, for MetricFlow

Earlier called the activation layer. See DESIGN.md section 20.4.
"""

from .tools import describe, make_semantic_tools
from .usage import ActivationMiddleware, tables_read, usage

__all__ = ["ActivationMiddleware", "describe", "make_semantic_tools", "tables_read", "usage"]
