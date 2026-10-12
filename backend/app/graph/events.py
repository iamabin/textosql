from typing import Any, Literal
from pydantic import BaseModel, Field

# TODO why?
class NodeEvent(BaseModel):
    type: str = "node_upadate"
    node: str
    status: Literal["pending", "running", "success", "error", "input_required"]
    content: str = ""
    # When creating an object, if this field is not provided,
    # the dict() function is called to create an empty dictionary for it.
    data: dict[str, Any] = Field(default_factory=dict)