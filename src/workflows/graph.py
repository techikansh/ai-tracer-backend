from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from src.workflows.nodes import (
    gap_analysis_node,
    requirements_approval_node,
    requirements_node,
    test_generation_node,
    tests_approval_node,
)
from src.workflows.state import WorkflowState


def build_graph():
    builder = StateGraph(WorkflowState)

    # Register nodes
    builder.add_node("requirements", requirements_node)
    builder.add_node("requirements_approval", requirements_approval_node)
    builder.add_node("test_generation", test_generation_node)
    builder.add_node("tests_approval", tests_approval_node)
    builder.add_node("gap_analysis", gap_analysis_node)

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
        lambda state: state["tests_approved"],
        {True: "gap_analysis", False: END},
    )

    builder.add_edge("gap_analysis", END)

    return builder.compile(checkpointer=InMemorySaver())


workflow = build_graph()


if __name__ == "__main__":
    import asyncio
    from uuid import uuid4

    from langgraph.types import Command

    from src.integrations.jira_client import fetch_jira_ticket

    async def main():
        ticket = await fetch_jira_ticket("KAN-7")
        config = {"configurable": {"thread_id": str(uuid4())}}

        result = await workflow.ainvoke({"ticket": ticket}, config=config)

        # Requirements review
        while True:
            print("\nRefined requirements:")
            print(result["requirements"].model_dump_json(indent=2))

            action = input("\nApprove, revise or reject? (a/r/x): ").strip().lower()

            if action == "a":
                decision = {"action": "approve"}

            elif action == "r":
                feedback = input("Feedback: ").strip()

                if not feedback:
                    continue

                decision = {"action": "revise", "feedback": feedback}

            elif action == "x":
                decision = {"action": "reject"}

            else:
                continue

            result = await workflow.ainvoke(
                Command(resume=decision), config=config
            )

            if action == "x":
                return

            if action == "a":
                break

        # Test case approval
        print("\nGenerated tests:")
        print(result["tests"].model_dump_json(indent=2))

        approved = input("\nApprove test cases? (y/n): ").strip().lower() == "y"

        result = await workflow.ainvoke(
            Command(resume=approved), config=config
        )

        if not approved:
            return

        # Gap analysis
        print("\nGap analysis:")
        print(result["gaps"].model_dump_json(indent=2))

    asyncio.run(main())