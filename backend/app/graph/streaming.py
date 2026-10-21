import asyncio
from contextvars import ContextVar

from app.graph.events import NodeEvent


_stream_queue: ContextVar[asyncio.Queue[NodeEvent] | None] = ContextVar(
    "stream_queue",
    default=None,
)

## TODO will be used in future
def set_stream_queue(queue: asyncio.Queue[NodeEvent] | None):
    return _stream_queue.set(queue)


def reset_stream_queue(token) -> None:
    _stream_queue.reset(token)


async def emit_node_stream(node: str, content: str) -> None:
    if not content: # no content then stop
        return
    queue = _stream_queue.get() # Find the message queue associated with the current task.
    if queue is None:
        return
    await queue.put(NodeEvent(node=node, status="running", content=content, data={}))