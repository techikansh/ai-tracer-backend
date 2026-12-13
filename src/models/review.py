from typing import Literal, Self

from pydantic import BaseModel, model_validator


class ReviewDecision(BaseModel):
    action: Literal["approve", "revise", "reject"]
    feedback: str | None = None

    @model_validator(mode="after")
    def validate_feedback(self) -> Self:
        if self.action == "revise" and (not self.feedback or not self.feedback.strip()):
            raise ValueError("Revision requires feedback")

        return self
