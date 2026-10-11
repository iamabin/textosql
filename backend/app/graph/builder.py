from functools import lru_cache

from langgraph.graph import END, START,StateGraph

from app.graph.constants import (
    END_NODE,
    EVIDENCE_RECALL_NODE,
    FEASIBILITY_ASSESSMENT_NODE,
    SCHEME_RECALL_NODE,
    TABLE_RELATION_NODE,
)
from app.graph.edges import ANSWERABLE_ROUTE, route_after_feasibility


from app.graph.nodes import RETRIEVAL_NODES
from app.graph.state import AgentState

@lru_cache
def build_graph():
    graph = StateGraph(
        AgentState
    )
    for name, node in RETRIEVAL_NODES.items():
        graph.add_node(name, node)
    graph.add_edge(START, EVIDENCE_RECALL_NODE)
    graph.add_edge(EVIDENCE_RECALL_NODE, SCHEME_RECALL_NODE)
    graph.add_edge(SCHEME_RECALL_NODE, TABLE_RELATION_NODE)
    graph.add_edge(TABLE_RELATION_NODE, FEASIBILITY_ASSESSMENT_NODE)
    graph.add_conditional_edges(
        FEASIBILITY_ASSESSMENT_NODE,
        route_after_feasibility,
        {
            ANSWERABLE_ROUTE: END,
            END_NODE: END,
        }
    )


    return graph.compile()