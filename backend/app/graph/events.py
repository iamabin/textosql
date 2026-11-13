from typing import Any
from pydantic import BaseModel, Field # Define structured models that allow for data validation
import json

from app.graph.state import NodeStatus
# prepare the data for frontend
class NodeEvent(BaseModel):
    type: str = "node_update"
    node: str
    status: NodeStatus
    content: str = ""
    # When creating an object, if this field is not provided,
    # the dict() function is called to create an empty dictionary for it.
    data: dict[str, Any] = Field(default_factory=dict)


def sse(event: BaseModel | dict[str, Any]) -> str:
    payload = event.model_dump(mode="json") if isinstance(event, BaseModel) else event
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"
