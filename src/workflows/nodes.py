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


def gap_review_node(state: WorkflowState):
    gaps = state["gaps"].gaps

    if not gaps:
        return {}

    # The answer looks like: {"selections": {"GAP-1": "comment"}}
    answer = interrupt(
        {
            "stage": "gap_review",
            "gaps": state["gaps"].model_dump(mode="json"),
        }
    )
    selections = answer["selections"]

    requirements_feedback = []
    tests_feedback = []

    for gap in gaps:
        if gap.id not in selections:
            continue

        feedback = (
            f"Gap: {gap.id}\n"
            f"Description: {gap.description}\n"
            f"Recommendation: {gap.recommendation}\n"
            f"Acceptance criteria: {gap.acceptance_criteria_ids}\n"
            f"Test cases: {gap.test_case_ids}\n"
            f"User feedback: {selections[gap.id]}"
        )

        if gap.target == "requirements_agent":
            requirements_feedback.append(feedback)
        else:
            tests_feedback.append(feedback)

    updates = {}

    if requirements_feedback:
        updates["requirements_review"] = ReviewDecision(
            action="revise",
            feedback="\n\n".join(requirements_feedback),
        )

        # New requirements mean the tests must be updated too.
        # Without this, all tests would be generated again from scratch.
        tests_feedback.append(
            "Review the existing test cases against the newly "
            "approved requirements. Update affected tests and "
            "preserve unaffected tests and their IDs."
        )

    if tests_feedback:
        updates["tests_review"] = ReviewDecision(
            action="revise",
            feedback="\n\n".join(tests_feedback),
        )

    # Log what this node sends back to the graph
    print("\nGAP REVIEW UPDATES:")

    for name, review in updates.items():
        print(f"\n--- {name} (action: {review.action}) ---")
        print(review.feedback)

    return updates


def final_approval_node(state: WorkflowState):
    decision = interrupt(
        {
            "stage": "final_review",
            "ticket_key": state["ticket"].key,
            "requirements": state["requirements"].model_dump(mode="json"),
            "tests": state["tests"].model_dump(mode="json"),
        }
    )

    review = ReviewDecision.model_validate(decision)

    return {"final_review": review}