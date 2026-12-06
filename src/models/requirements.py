from pydantic import BaseModel, Field


class AcceptanceCriterion(BaseModel):
    id: str = Field(description="Unique criterion ID, e.g. AC-1")
    description: str = Field(
        description="A measurable and testable acceptance criterion"
    )


class RefinedRequirements(BaseModel):
    refined_description: str
    acceptance_criteria: list[AcceptanceCriterion]
    definition_of_done: list[str]
    assumptions: list[str]
    missing_requirements: list[str]
    open_questions: list[str]
