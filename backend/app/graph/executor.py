from collections.abc import AsyncIterator
from contextlib import aclosing
from typing import Any
from uuid import uuid4

from langgraph.types import Command

from app.graph.builder import build_graph
from app.graph.constants import (
    HUMAN_FEEDBACK_NODE,
    PLANNER_NODE,
    SQL_GENERATE_NODE,
    PYTHON_GENERATE_NODE,
    PYTHON_ANALYZE_NODE,
    REPORT_GENERATOR_NODE,
)
from app.graph.events import NodeEvent
from app.graph.state import AgentState


STREAMING_NODES = {
    PLANNER_NODE,
    SQL_GENERATE_NODE,
    PYTHON_GENERATE_NODE,
    PYTHON_ANALYZE_NODE,
    REPORT_GENERATOR_NODE,
}


class GraphAgentExecutor:
    async def start(
        self,
        message: str,
        database_id: str,
        thread_id: str | None = None,
    ) -> AsyncIterator[NodeEvent | dict[str, Any]]:
        """Start a new run and stream its events."""

        graph = build_graph()
        thread_id = thread_id or str(uuid4())
        config = {"configurable": {"thread_id": thread_id}}

        state: AgentState = {
            "input": message,
            "database_id": database_id,
            "thread_id": thread_id,
            "current_step": 1,
            "execution_outputs": {},
        }

        current_node = "LangGraph"

        try:
            # Start with a new State.
            stream = graph.astream(
                state,
                config=config,
                stream_mode=["messages", "tasks", "updates"],
                version="v2",
            )

            async with aclosing(stream):
                async for part in stream:
                    mode = part["type"]
                    payload = part["data"]

                    if mode == "messages":
                        message, metadata = payload
                        node = metadata.get("langgraph_node")

                        if node in STREAMING_NODES and message.text:
                            yield NodeEvent(
                                node=node,
                                status="running",
                                content=message.text,
                                data={"thread_id": thread_id},
                            )

                    elif mode == "tasks":
                        current_node = payload["name"]
                        ## filter error if there is any 
                        if (
                            payload.get("error") is not None
                            or payload.get("interrupts")
                        ):
                            continue

                        if "result" not in payload:
                            yield NodeEvent(
                                node=current_node,
                                status="running",
                                data={"thread_id": thread_id},
                            )
                        else:
                            result = payload["result"] or {}

                            data = {}
                            for key, value in result.items():
                                if key != "execution_outputs":
                                    data[key] = value

                            data["thread_id"] = thread_id

                            yield NodeEvent(
                                node=current_node,
                                status="success",
                                data=data,
                            )

                    elif mode == "updates":
                        if "__interrupt__" in payload:
                            snapshot = await graph.aget_state(config)
                            saved_state = snapshot.values

                            yield NodeEvent(
                                node=HUMAN_FEEDBACK_NODE,
                                status="input_required",
                                data={
                                    "thread_id": thread_id,
                                    "confirmation_approved": saved_state.get(
                                        "confirmation_approved"
                                    ),
                                    "confirmation_feedback": saved_state.get(
                                        "confirmation_feedback", ""
                                    ),
                                    "human_next_node": saved_state.get(
                                        "human_next_node", ""
                                    ),
                                },
                            )

                            # End this request and wait for resume().
                            return

            snapshot = await graph.aget_state(config)

            yield {
                "type": "completed",
                "thread_id": thread_id,
                "report": snapshot.values.get("report", ""),
            }

        except Exception as exc:
            yield NodeEvent(
                node=current_node,
                status="error",
                content=str(exc),
                data={"thread_id": thread_id},
            )

    async def resume(
        self,
        thread_id: str,
        approved: bool,
        feedback: str = "",
    ) -> AsyncIterator[NodeEvent | dict[str, Any]]:
        """Resume a saved run and stream its events."""

        graph = build_graph()
        config = {"configurable": {"thread_id": thread_id}}

        snapshot = await graph.aget_state(config)

        if not snapshot.values:
            yield {
                "type": "error",
                "message": f"Unknown thread_id: {thread_id}",
            }
            return

        if snapshot.next != (HUMAN_FEEDBACK_NODE,):
            yield {
                "type": "error",
                "message": "This thread is not waiting for approval",
            }
            return

        command = Command(update={
            "confirmation_approved": approved,
            "confirmation_feedback": feedback,
        })

        current_node = "LangGraph"

        try:
            # Continue the saved run with the user's decision.
            stream = graph.astream(
                command,
                config=config,
                stream_mode=["messages", "tasks", "updates"],
                version="v2",
            )

            async with aclosing(stream):
                async for part in stream:
                    mode = part["type"]
                    payload = part["data"]

                    if mode == "messages":
                        message, metadata = payload
                        node = metadata.get("langgraph_node")

                        if node in STREAMING_NODES and message.text:
                            yield NodeEvent(
                                node=node,
                                status="running",
                                content=message.text,
                                data={"thread_id": thread_id},
                            )

                    elif mode == "tasks":
                        current_node = payload["name"]

                        if (
                            payload.get("error") is not None
                            or payload.get("interrupts")
                        ):
                            continue

                        if "result" not in payload:
                            yield NodeEvent(
                                node=current_node,
                                status="running",
                                data={"thread_id": thread_id},
                            )
                            continue

                        result = payload["result"] or {}

                        if current_node == HUMAN_FEEDBACK_NODE:
                            snapshot = await graph.aget_state(config)
                            review = dict(snapshot.values)
                            review.update(result)

                            needs_input = (
                                review.get("human_next_node") == "input_required"
                            )

                            yield NodeEvent(
                                node=current_node,
                                status=(
                                    "input_required" if needs_input else "success"
                                ),
                                data={
                                    "thread_id": thread_id,
                                    "confirmation_approved": review.get(
                                        "confirmation_approved"
                                    ),
                                    "confirmation_feedback": review.get(
                                        "confirmation_feedback", ""
                                    ),
                                    "human_next_node": review.get(
                                        "human_next_node", ""
                                    ),
                                },
                            )

                            if needs_input:
                                return

                        else:
                            data = {
                                key: value
                                for key, value in result.items()
                                if key != "execution_outputs"
                            }
                            data["thread_id"] = thread_id

                            yield NodeEvent(
                                node=current_node,
                                status="success",
                                data=data,
                            )

                    elif mode == "updates":
                        # Rejected plans can be revised and paused again.
                        if "__interrupt__" in payload:
                            snapshot = await graph.aget_state(config)
                            saved_state = snapshot.values

                            yield NodeEvent(
                                node=HUMAN_FEEDBACK_NODE,
                                status="input_required",
                                data={
                                    "thread_id": thread_id,
                                    "confirmation_approved": saved_state.get(
                                        "confirmation_approved"
                                    ),
                                    "confirmation_feedback": saved_state.get(
                                        "confirmation_feedback", ""
                                    ),
                                    "human_next_node": saved_state.get(
                                        "human_next_node", ""
                                    ),
                                },
                            )
                            return

            snapshot = await graph.aget_state(config)

            yield {
                "type": "completed",
                "thread_id": thread_id,
                "report": snapshot.values.get("report", ""),
            }

        except Exception as exc:
            yield NodeEvent(
                node=current_node,
                status="error",
                content=str(exc),
                data={"thread_id": thread_id},
            )


graph_executor = GraphAgentExecutor()