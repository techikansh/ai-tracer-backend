from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from src.workflows.nodes import (
    gap_analysis_node,
    requirements_approval_node,
    requirements_node,
    test_generation_node,
)
from src.workflows.state import WorkflowState


def build_graph():
    builder = StateGraph(WorkflowState)

    # Register nodes
    builder.add_node("requirements", requirements_node)
    builder.add_node("requirements_approval", requirements_approval_node)
    builder.add_node("test_generation", test_generation_node)
    builder.add_node("gap_analysis", gap_analysis_node)

    # Define execution order
    builder.add_edge(START, "requirements")
    builder.add_edge("requirements", "requirements_approval")

    builder.add_conditional_edges(
        "requirements_approval",
        lambda state: state["requirements_approved"],
        {True: "test_generation", False: END},
    )

    # builder.add_edge("requirements", "test_generation")
    builder.add_edge("test_generation", "gap_analysis")
    builder.add_edge("gap_analysis", END)

    return builder.compile(checkpointer=InMemorySaver())


workflow = build_graph()

if __name__ == "__main__":
    import asyncio
    from uuid import uuid4

    from langgraph.types import Command

    from src.integrations.jira_client import fetch_jira_ticket

    async def main():
        ticket = await fetch_jira_ticket("KAN-5")

        config = {"configurable": {"thread_id": str(uuid4())}}

        result = await workflow.ainvoke({"ticket": ticket}, config=config)

        print("\nRefined requirements:")
        print(result["requirements"].model_dump_json(indent=2))

        decision = input("\nApprove requirements? (y/n): ")

        while decision.lower().strip() not in ("y", "n"):
            decision = input("Please enter y or n: ")

        approved = decision.lower().strip() == "y"

        result = await workflow.ainvoke(Command(resume=approved), config=config)

        if not result["requirements_approved"]:
            print("Requirements rejected.")
            return

        print("\nGenerated tests:")
        print(result["tests"].model_dump_json(indent=2))

        print("\nGap analysis:")
        print(result["gaps"].model_dump_json(indent=2))

    asyncio.run(main())
