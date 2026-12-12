from langgraph.types import interrupt

from src.agents.gap_analysis_agent import analyze_gaps
from src.agents.requirements_agent import refine_requirements
from src.agents.test_generation_agent import generate_tests
from src.workflows.state import WorkflowState


async def requirements_node(state: WorkflowState) -> dict:
    requirements = await refine_requirements(state["ticket"])

    return {"requirements": requirements}


async def test_generation_node(state: WorkflowState) -> dict:
    tests = await generate_tests(state["requirements"])

    return {"tests": tests}


async def gap_analysis_node(state: WorkflowState) -> dict:
    gaps = await analyze_gaps(
        state["requirements"],
        state["tests"]
    )

    return {"gaps": gaps}


def requirements_approval_node(state: WorkflowState) -> dict:
    requirements = state["requirements"].model_dump(mode="json")

    response = interrupt({
        "message": "Please review the refined requirements.",
        "requirements": requirements,
    })

    is_approved = False
    if response is True:
        is_approved = True

    return {"requirements_approved": is_approved}


def tests_approval_node(state: WorkflowState) -> dict:
    tests = state["tests"].model_dump(mode="json")
    approved = interrupt({
        "message": "Please review the generated test cases.",
        "tests": tests
    })

    is_approved = False
    if approved is True:
        is_approved = True  

    return {"tests_approved": is_approved}