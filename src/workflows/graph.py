from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from src.workflows.nodes import (
    final_approval_node,
    gap_analysis_node,
    gap_review_node,
    requirements_approval_node,
    requirements_node,
    test_generation_node,
    tests_approval_node,
)
from src.workflows.state import WorkflowState


def route_gap_review(state: WorkflowState):
    # Both are "approve" here, unless gap_review just set one to "revise"
    if state["requirements_review"].action == "revise":
        return "requirements"

    if state["tests_review"].action == "revise":
        return "test_generation"

    return "finish"


def build_graph():
    builder = StateGraph(WorkflowState)

    # Register nodes
    builder.add_node("requirements", requirements_node)
    builder.add_node("requirements_approval", requirements_approval_node)
    builder.add_node("test_generation", test_generation_node)
    builder.add_node("tests_approval", tests_approval_node)
    builder.add_node("gap_analysis", gap_analysis_node)
    builder.add_node("gap_review", gap_review_node)
    builder.add_node("final_approval", final_approval_node)

    # Define edges
    builder.add_edge(START, "requirements")
    builder.add_edge("requirements", "requirements_approval")

    builder.add_conditional_edges(
        "requirements_approval",
        lambda state: state["requirements_review"].action,
        {
            "approve": "test_generation",
            "revise": "requirements",
            "reject": END,
        },
    )

    builder.add_edge("test_generation", "tests_approval")

    builder.add_conditional_edges(
        "tests_approval",
        lambda state: state["tests_review"].action,
        {
            "approve": "gap_analysis",
            "revise": "test_generation",
            "reject": END,
        },
    )

    builder.add_edge("gap_analysis", "gap_review")
    builder.add_conditional_edges(
        "gap_review",
        route_gap_review,
        {
            "requirements": "requirements",
            "test_generation": "test_generation",
            "finish": "final_approval",
        },
    )

    builder.add_edge("final_approval", END)

    return builder.compile(checkpointer=InMemorySaver())


workflow = build_graph()


if __name__ == "__main__":
    import asyncio
    from uuid import uuid4

    from langgraph.types import Command

    from src.integrations.jira_client import fetch_jira_ticket

    def request_review():
        while True:
            action = input("\nApprove, revise or reject? (a/r/x): ").strip().lower()

            if action == "a":
                return {"action": "approve"}

            if action == "x":
                return {"action": "reject"}

            if action == "r":
                feedback = input("Feedback: ").strip()

                if feedback:
                    return {"action": "revise", "feedback": feedback}

    def request_gap_review(gaps):
        selections = {}

        while True:
            action = input("\nReview gaps or reject all? (r/x): ").strip().lower()

            if action == "x":
                return {}

            if action == "r":
                break

        for gap in gaps:
            print(f"\n{gap.id}: {gap.description}")
            print(f"Severity: {gap.severity}")
            print(f"Target: {gap.target}")
            print(f"Recommendation: {gap.recommendation}")

            while True:
                action = input("Resolve or reject? (r/x): ").strip().lower()

                if action == "x":
                    break

                if action == "r":
                    feedback = input("Additional feedback (optional): ").strip()

                    selections[gap.id] = feedback
                    break

        return selections

    def request_final_review():
        while True:
            action = input("\nApprove for Jira? (a/x): ").strip().lower()

            if action == "a":
                return {"action": "approve"}

            if action == "x":
                return {"action": "reject"}

    async def main():
        ticket = await fetch_jira_ticket("KAN-5")
        config = {"configurable": {"thread_id": str(uuid4())}}

        result = await workflow.ainvoke({"ticket": ticket}, config=config)

        # The graph pauses every time it needs you. Keep answering until it ends.
        while result.get("__interrupt__"):
            stage = result["__interrupt__"][0].value["stage"]

            if stage == "requirements_review":
                print("\nREQUIREMENTS:")
                print(result["requirements"].model_dump_json(indent=2))
                answer = request_review()

            elif stage == "tests_review":
                print("\nTESTS:")
                print(result["tests"].model_dump_json(indent=2))
                answer = request_review()

            elif stage == "gap_review":
                print("\nGAP ANALYSIS:")
                print(result["gaps"].model_dump_json(indent=2))
                selections = request_gap_review(result["gaps"].gaps)
                print("\nSelected gaps:")
                print(selections)
                # Wrapped because LangGraph ignores an empty {} answer
                answer = {"selections": selections}

            else:  # final_review
                # With no gaps there was no gap review, so say it here
                if not result["gaps"].gaps:
                    print("\nNo gaps found.")

                print("\nFINAL REVIEW:")
                print(result["requirements"].model_dump_json(indent=2))
                print(result["tests"].model_dump_json(indent=2))
                answer = request_final_review()

            result = await workflow.ainvoke(Command(resume=answer), config=config)

    asyncio.run(main())
