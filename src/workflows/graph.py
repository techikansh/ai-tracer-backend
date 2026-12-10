from langgraph.graph import END, START, StateGraph

from src.workflows.nodes import (
    gap_analysis_node,
    requirements_node,
    test_generation_node,
)
from src.workflows.state import WorkflowState


def build_graph():
    builder = StateGraph(WorkflowState)

    # Register nodes
    builder.add_node("requirements", requirements_node)
    builder.add_node("test_generation", test_generation_node)
    builder.add_node("gap_analysis", gap_analysis_node)

    # Define execution order
    builder.add_edge(START, "requirements")
    builder.add_edge("requirements", "test_generation")
    builder.add_edge("test_generation", "gap_analysis")
    builder.add_edge("gap_analysis", END)

    return builder.compile()


workflow = build_graph()

if __name__ == "__main__":
    import asyncio

    from src.integrations.jira_client import fetch_jira_ticket

    async def main():
        print("Fetching Jira ticket...")
        ticket = await fetch_jira_ticket("KAN-5")

        print("Executing workflow...")
        result = await workflow.ainvoke({"ticket": ticket})

        print("\nRefined requirements:")
        print(result["requirements"].model_dump_json(indent=2))

        print("\nGenerated tests:")
        print(result["tests"].model_dump_json(indent=2))

        print("\nGap analysis:")
        print(result["gaps"].model_dump_json(indent=2))

    asyncio.run(main())
