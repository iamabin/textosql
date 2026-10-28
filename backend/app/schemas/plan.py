from typing import Literal

from pydantic import BaseModel


ToolName = Literal[
    "SQL_GENERATE_NODE",
    "PYTHON_GENERATE_NODE",
    "REPORT_GENERATOR_NODE",
]


class ToolParameters(BaseModel):
    instruction: str | None = None
    summary_and_recommendations: str | None = None
    sql_query: str | None = None


class PlanStep(BaseModel):
    step: int
    tool_to_use: ToolName
    tool_parameters: ToolParameters


class Plan(BaseModel):
    thought_process: str
    execution_plan: list[PlanStep]