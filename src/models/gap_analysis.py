from typing import Literal

from pydantic import BaseModel, Field


class Gap(BaseModel):
    id: str = Field(description="Unique gap ID, e.g. GAP-1")

    category: Literal[
        "missing_coverage",
        "partial_coverage",
        "inconsistency",
        "unjustified_test",
        "redundant_test",
        "untestable_requirement"
    ]

    severity: Literal["low", "medium", "high"]

    description: str

    acceptance_criteria_ids: list[str]
    test_case_ids: list[str]

    recommendation: str

    target: Literal[
        "requirements_agent",
        "test_generation_agent",
        "human"
    ]


class GapAnalysis(BaseModel):
    summary: str
    gaps: list[Gap]