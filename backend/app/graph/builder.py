from functools import lru_cache

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph



from app.graph.constants import (
    END_NODE,
    EVIDENCE_RECALL_NODE,
    FEASIBILITY_ASSESSMENT_NODE,
    HUMAN_FEEDBACK_NODE,
    PLAN_EXECUTE_NODE,
    PLANNER_NODE,
    PYTHON_ANALYZE_NODE,
    PYTHON_EXECUTE_NODE,
    PYTHON_GENERATE_NODE,
    REPORT_GENERATOR_NODE,
    SCHEME_RECALL_NODE,
    SQL_EXECUTE_NODE,
    SQL_GENERATE_NODE,
    TABLE_RELATION_NODE,
)
from app.graph.edges import (
    HUMAN_ROUTE_MAP,
    PLAN_EXECUTION_ROUTE_MAP,
    route_after_feasibility,
    route_after_human_feedback,
    route_after_plan_execution,
)
from app.graph.nodes import (
    evidence_recall_node,
    feasibility_node,
    human_feedback_node,
    plan_execution_node,
    planner_node,
    python_analysis_node,
    python_execution_node,
    python_generation_node,
    report_generation_node,
    schema_recall_node,
    sql_execution_node,
    sql_generation_node,
    table_relation_node,
)
from app.graph.state import AgentState



@lru_cache(maxsize=1)
def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node(EVIDENCE_RECALL_NODE, evidence_recall_node)
    graph.add_node(SCHEME_RECALL_NODE, schema_recall_node)
    graph.add_node(TABLE_RELATION_NODE, table_relation_node)
    graph.add_node(FEASIBILITY_ASSESSMENT_NODE, feasibility_node)
    graph.add_node(PLANNER_NODE, planner_node)
    graph.add_node(HUMAN_FEEDBACK_NODE, human_feedback_node)
    graph.add_node(PLAN_EXECUTE_NODE, plan_execution_node)
    graph.add_node(SQL_GENERATE_NODE, sql_generation_node)
    graph.add_node(SQL_EXECUTE_NODE, sql_execution_node)
    graph.add_node(PYTHON_GENERATE_NODE, python_generation_node)
    graph.add_node(PYTHON_EXECUTE_NODE, python_execution_node)
    graph.add_node(PYTHON_ANALYZE_NODE, python_analysis_node)
    graph.add_node(REPORT_GENERATOR_NODE, report_generation_node)

    graph.add_edge(START, EVIDENCE_RECALL_NODE)
    graph.add_edge(EVIDENCE_RECALL_NODE, SCHEME_RECALL_NODE)
    graph.add_edge(SCHEME_RECALL_NODE, TABLE_RELATION_NODE)
    graph.add_edge(TABLE_RELATION_NODE, FEASIBILITY_ASSESSMENT_NODE)
    graph.add_conditional_edges(
        FEASIBILITY_ASSESSMENT_NODE,
        route_after_feasibility,
        {PLANNER_NODE: PLANNER_NODE, END_NODE: END},
    )
    graph.add_edge(PLANNER_NODE, HUMAN_FEEDBACK_NODE)
    graph.add_conditional_edges(
        HUMAN_FEEDBACK_NODE,
        route_after_human_feedback,
        {**HUMAN_ROUTE_MAP, END_NODE: END},
    )
    graph.add_conditional_edges(
        PLAN_EXECUTE_NODE,
        route_after_plan_execution,
        {**PLAN_EXECUTION_ROUTE_MAP, END_NODE: END},
    )
    graph.add_edge(SQL_GENERATE_NODE, SQL_EXECUTE_NODE)
    graph.add_edge(SQL_EXECUTE_NODE, PLAN_EXECUTE_NODE)
    graph.add_edge(PYTHON_GENERATE_NODE, PYTHON_EXECUTE_NODE)
    graph.add_edge(PYTHON_EXECUTE_NODE, PYTHON_ANALYZE_NODE)
    graph.add_edge(PYTHON_ANALYZE_NODE, PLAN_EXECUTE_NODE)
    graph.add_edge(REPORT_GENERATOR_NODE, END)
    return graph.compile(
        checkpointer=MemorySaver(),
        interrupt_before=[HUMAN_FEEDBACK_NODE],
    )


if __name__== "__main__":
    app = build_graph()
    with open("graph.png", "wb") as f:
        f.write(app.get_graph().draw_mermaid_png())
