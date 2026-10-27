from typing import Literal

from pydantic import AliasChoices, BaseModel, Field

from app.graph.constants import (
    PYTHON_GENERATE_NODE,
    REPORT_GENERATOR_NODE,
    SQL_GENERATE_NODE,
)
### TODO Why design like this
ToolName = Literal["sql", "python", "report", "SQL_GENERATE_NODE", "PYTHON_GENERATE_NODE", "REPORT_GENERATOR_NODE"]


## convert input data into objects that are well-structured, validated, and easy to use.
class ToolParameters(BaseModel):
    '''
       convert input data into objects that are well-structured, validated, and easy to use.
    '''

    instruction: str | None = None
    summary_and_recommendations: str | None = None
    sql_query: str | None = None


class PlanStep(BaseModel):
    step: int = Field(validation_alias=AliasChoices("step", "id"))
    tool_to_use: ToolName = Field(validation_alias=AliasChoices("tool_to_use", "tool"))
    tool_parameters: ToolParameters = Field(
        default_factory=ToolParameters,
        validation_alias=AliasChoices("tool_parameters", "parameters"),
    )
    name: str | None = None

    @property
    def normalized_tool(self) -> str:
        if self.tool_to_use == "sql":
            return SQL_GENERATE_NODE
        if self.tool_to_use == "python":
            return PYTHON_GENERATE_NODE
        if self.tool_to_use == "report":
            return REPORT_GENERATOR_NODE
        return self.tool_to_use

    @property
    def instruction(self) -> str:
        return self.tool_parameters.instruction or self.tool_parameters.summary_and_recommendations or ""



class Plan(BaseModel):
    thought_process: str = Field(validation_alias=AliasChoices("thought_process", "summary"))
    execution_plan: list[PlanStep] = Field(validation_alias=AliasChoices("execution_plan", "steps"))

    @property
    def summary(self) -> str:
        return self.thought_process

    @property
    def steps(self) -> list[PlanStep]:
        return self.execution_plan

    def to_state(self) -> dict:
        return {
            "summary": self.thought_process,
            "thought_process": self.thought_process,
            "steps": [
                {
                    "id": step.step,
                    "step": step.step,
                    "name": step.name or f"Step {step.step}",
                    "tool": step.normalized_tool,
                    "tool_to_use": step.normalized_tool,
                    "instruction": step.instruction,
                    "parameters": step.tool_parameters.model_dump(exclude_none=True),
                    "tool_parameters": step.tool_parameters.model_dump(exclude_none=True),
                }
                for step in self.execution_plan
            ],
            "execution_plan": [
                {
                    "step": step.step,
                    "tool_to_use": step.normalized_tool,
                    "tool_parameters": step.tool_parameters.model_dump(exclude_none=True),
                }
                for step in self.execution_plan
            ],
        }