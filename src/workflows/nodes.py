from langgraph.types import interrupt

from src.agents.gap_analysis_agent import analyze_gaps
from src.agents.requirements_agent import (
    refine_requirements,
    revise_requirements,
)
from src.agents.test_generation_agent import (
    generate_tests,
    revise_tests,
)
from src.models.review import ReviewDecision
from src.workflows.state import WorkflowState


async def requirements_node(state: WorkflowState):
    review = state.get("requirements_review")

    if review and review.action == "revise":
        requirements = await revise_requirements(
            state["ticket"],
            state["requirements"],
            review.feedback,
        )
    else:
        requirements = await refine_requirements(state["ticket"])

    return {"requirements": requirements}


async def test_generation_node(state: WorkflowState):
    review = state.get("tests_review")

    if review and review.action == "revise":
        tests = await revise_tests(
            state["requirements"],
            state["tests"],
            review.feedback,
        )
    else:
        tests = await generate_tests(state["requirements"])

    return {"tests": tests}


async def gap_analysis_node(state: WorkflowState) -> dict:
    gaps = await analyze_gaps(state["requirements"], state["tests"])

    return {"gaps": gaps}


def requirements_approval_node(state: WorkflowState):
    decision = interrupt(
        {
            "stage": "requirements_review",
            "requirements": state["requirements"].model_dump(mode="json"),
        }
    )

    review = ReviewDecision.model_validate(decision)

    return {"requirements_review": review}


def tests_approval_node(state: WorkflowState):
    decision = interrupt(
        {
            "stage": "tests_review",
            "tests": state["tests"].model_dump(mode="json"),
        }
    )

    review = ReviewDecision.model_validate(decision)

    return {"tests_review": review}
