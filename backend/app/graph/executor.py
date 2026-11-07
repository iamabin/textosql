from collections.abc import AsyncIterator
from contextlib import aclosing
from typing import Any
from uuid import uuid4

from langgraph.types import Command

from app.graph.builder import build_graph
from app.graph.constants import (
    HUMAN_FEEDBACK_NODE, PLANNER_NODE, SQL_GENERATE_NODE,
    PYTHON_GENERATE_NODE, PYTHON_ANALYZE_NODE, REPORT_GENERATOR_NODE,
)
from app.graph.events import NodeEvent
from app.graph.state import AgentState, NodeStatus


STREAMING_NODES = {
    PLANNER_NODE, SQL_GENERATE_NODE, PYTHON_GENERATE_NODE,
    PYTHON_ANALYZE_NODE, REPORT_GENERATOR_NODE,
}


class GraphAgentExecutor:
    async def start(
        self, message: str, database_id: str, thread_id: str | None = None,
    ) -> AsyncIterator[NodeEvent | dict[str, Any]]:
        thread_id = thread_id or str(uuid4())
        state: AgentState = {
            "input": message,
            "database_id": database_id,
            "thread_id": thread_id,
            "current_step": 1,
            "execution_outputs": {},
        }
        async with aclosing(self._run_graph(state, thread_id)) as events:
            async for event in events:
                yield event

    async def resume(
        self, thread_id: str, approved: bool, feedback: str,
    ) -> AsyncIterator[NodeEvent | dict[str, Any]]:
        snapshot = await build_graph().aget_state({"configurable": {"thread_id": thread_id}})
        if not snapshot.values:
            yield {"type": "error", "message": f"Unknown thread_id: {thread_id}"}
            return
        if snapshot.next != (HUMAN_FEEDBACK_NODE,):
            yield {"type": "error", "message": "This thread is not waiting for approval"}
            return
        command = Command(update={
            "confirmation_approved": approved,
            "confirmation_feedback": feedback,
        })
        async with aclosing(self._run_graph(command, thread_id)) as events:
            async for event in events:
                yield event

    async def _run_graph(
        self, graph_input: AgentState | Command, thread_id: str,
    ) -> AsyncIterator[NodeEvent | dict[str, Any]]:
        graph = build_graph()
        config = {"configurable": {"thread_id": thread_id}}
        current_node = "LangGraph"
        stream = graph.astream(
            graph_input, config=config,
            stream_mode=["messages", "tasks", "updates"], version="v2",
        )
        try:
            async with aclosing(stream):
                async for part in stream:
                    payload = part["data"]
                    if part["type"] == "messages":
                        message, metadata = payload
                        node = metadata.get("langgraph_node")
                        if node in STREAMING_NODES and message.text:
                            yield NodeEvent(
                                node=node, status="running", content=message.text,
                                data={"thread_id": thread_id},
                            )
                    elif part["type"] == "updates":
                        if "__interrupt__" in payload:
                            snapshot = await graph.aget_state(config)
                            yield self._review_event(snapshot.values, thread_id, "input_required")
                            return
                    elif part["type"] == "tasks":
                        current_node = payload["name"]
                        if payload.get("error") is not None or payload.get("interrupts"):
                            # The graph raises failures; updates supplies the pause event.
                            continue
                        if "result" not in payload:
                            yield NodeEvent(node=current_node, status="running", data={"thread_id": thread_id})
                            continue
                        result = payload["result"] or {}
                        if current_node == HUMAN_FEEDBACK_NODE:
                            snapshot = await graph.aget_state(config)
                            review = dict(snapshot.values)
                            review.update(result)
                            status = "input_required" if review.get("human_next_node") == "input_required" else "success"
                            yield self._review_event(review, thread_id, status)
                            if status == "input_required":
                                return
                        else:
                            # Send the node update, without repeating all past execution outputs.
                            data = {key: value for key, value in result.items() if key != "execution_outputs"}
                            data["thread_id"] = thread_id
                            yield NodeEvent(node=current_node, status="success", data=data)
            snapshot = await graph.aget_state(config)
            yield {"type": "completed", "thread_id": thread_id, "report": snapshot.values.get("report", "")}
        except Exception as exc:
            yield NodeEvent(node=current_node, status="error", content=str(exc), data={"thread_id": thread_id})

    @staticmethod
    def _review_event(state: dict, thread_id: str, status: NodeStatus) -> NodeEvent:
        return NodeEvent(
            node=HUMAN_FEEDBACK_NODE,
            status=status,
            data={
                "thread_id": thread_id,
                "confirmation_approved": state.get("confirmation_approved"),
                "confirmation_feedback": state.get("confirmation_feedback", ""),
                "human_next_node": state.get("human_next_node", ""),
            },
        )


graph_executor = GraphAgentExecutor()