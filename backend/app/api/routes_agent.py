from collections.abc import AsyncIterator # used for return the async stuff
from contextlib import aclosing # make sure the async Iterator is closed properly after use
from uuid import uuid4 # to generate the uuid randomly

from fastapi import APIRouter, HTTPException # used to create the APIs HTTP error code
from fastapi.responses import StreamingResponse
from app.schemas.api import HealthResponse

from app.schemas.agent import StartRunRequest, ResumeRunRequest
from app.graph.builder import build_graph
from app.graph.constants import HUMAN_FEEDBACK_NODE
from app.graph.events import NodeEvent, sse
from app.graph.executor import graph_executor



router = APIRouter()
active_threads: set[str] = set()


async def stream_events(
        events:AsyncIterator[NodeEvent | dict],thread_id : str,

)-> AsyncIterator[str]:
    try:
        async with aclosing(events):
            async for event in events:
                yield sse(event)
    finally: ## the id can be deleted event there is an error break
        active_threads.discard(thread_id)

def stream_response(events: AsyncIterator[NodeEvent | dict], thread_id: str) -> StreamingResponse:
    return StreamingResponse(
        stream_events(events, thread_id),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )

@router.get("/health", response_model=HealthResponse, tags=["health"])
async def health() -> HealthResponse:
    return HealthResponse()
@ router.post("/api/agent/runs", tags=["agent"])
async def start_run(body: StartRunRequest):
    if not body.message.strip() or not body.database_id.strip():
        raise HTTPException(422, "message and database_id must not be blank")

    thread_id = str(uuid4())
    active_threads.add(thread_id)
    return stream_response(
        graph_executor.start(body.message, body.database_id, thread_id),
        thread_id,
    )

@router.post("/api/agent/runs/{thread_id}/resume", tags=["agent"])
async def resume_run(thread_id:str, body:ResumeRunRequest):
    if thread_id in active_threads:
        raise HTTPException(409,"This thread is already running")
    active_threads.add(thread_id)
    try:
        snapshot = await build_graph().aget_state({'configurable':{"thread_id":thread_id}})
        if not snapshot.values:
            raise HTTPException(404, "Unknown thread_id")
        if snapshot.next != (HUMAN_FEEDBACK_NODE,):
            raise HTTPException(409, "This thread is not waiting for approval")

    except BaseException:
        active_threads.discard(thread_id)
        raise

    return stream_response(
        graph_executor.resume(thread_id, body.approved, body.feedback), thread_id,
    )