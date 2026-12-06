from typing import Literal

from pydantic import BaseModel, Field


class TestStep(BaseModel):
    action: str
    expected_result: str


class TestCase(BaseModel):
    id: str = Field(description="Unique test case ID, e.g. TC-1")
    title: str
    acceptance_criteria_ids: list[str]
    test_type: Literal["positive", "negative", "edge_case"]
    priority: Literal["low", "medium", "high"]
    preconditions: list[str]
    steps: list[TestStep]
    expected_result: str


class GeneratedTests(BaseModel):
    test_cases: list[TestCase]