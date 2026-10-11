from app.graph.constants import (
    EVIDENCE_RECALL_NODE,
    SCHEME_RECALL_NODE,
    TABLE_RELATION_NODE,
    FEASIBILITY_ASSESSMENT_NODE,

)
from app.graph.nodes.evidence_recall import evidence_recall_node
from app.graph.nodes.schema_recall import schema_recall_node
from app.graph.nodes.table_relation import table_relation_node
from app.graph.nodes.feasibility import feasibility_node

RETRIEVAL_NODES = {
    EVIDENCE_RECALL_NODE: evidence_recall_node,
    SCHEME_RECALL_NODE: schema_recall_node,
    TABLE_RELATION_NODE: table_relation_node,
    FEASIBILITY_ASSESSMENT_NODE: feasibility_node,

}

__all__ = [
    "evidence_recall_node",
    "schema_recall_node",
    "table_relation_node",
    "feasibility_node",
    "RETRIEVAL_NODES",
]