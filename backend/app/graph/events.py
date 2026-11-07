from typing import Any
from pydantic import BaseModel, Field

from app.graph.state import NodeStatus
# TODO why?
class NodeEvent(BaseModel):
    type: str = "node_update"
    node: str
    status: NodeStatus
    content: str = ""
    # When creating an object, if this field is not provided,
    # the dict() function is called to create an empty dictionary for it.
    data: dict[str, Any] = Field(default_factory=dict)