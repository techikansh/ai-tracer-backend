import asyncio
import json
import os
from typing import cast

import httpx2
from mcp import Client
from mcp.client.streamable_http import streamable_http_client
from mcp.types import TextContent

from src.models.ticket import JiraTicket, JiraTicketDetail


async def call_jira_tool(tool_name: str, arguments: dict) -> dict:

    url = os.environ["ATLASSIAN_MCP_URL"]
    email = os.environ["ATLASSIAN_EMAIL"]
    token = os.environ["ATLASSIAN_API_TOKEN"]
    cloud_id = os.environ["ATLASSIAN_CLOUD_ID"]

    async with httpx2.AsyncClient(
        auth=httpx2.BasicAuth(email, token),
        timeout=httpx2.Timeout(30.0, read=300.0),
    ) as http_client:
        transport = streamable_http_client(
            url,
            http_client=http_client,
        )

        async with Client(transport) as client:
            result = await client.call_tool(
                tool_name,
                {
                    **arguments,
                    "cloudId": cloud_id,
                },
            )

            if result.is_error:
                raise RuntimeError(str(result.content))

            payload = json.loads(cast(TextContent, result.content[0]).text)
            return payload["data"]


def map_jira_ticket(issue: dict) -> JiraTicket:
    fields = issue["fields"]

    return JiraTicket(
        id=issue["id"],
        key=issue["key"],
        summary=fields["summary"],
        status=fields["status"]["name"],
        priority=(fields.get("priority") or {}).get("name"),
        assignee=(fields.get("assignee") or {}).get("displayName"),
        issue_type=(fields.get("issuetype") or {}).get("name"),
    )


async def fetch_jira_tickets() -> list[JiraTicket]:

    data = await call_jira_tool(
        "searchJiraIssuesUsingJql",
        {
            "jql": "project = KAN ORDER BY created DESC",
            "maxResults": 10,
        },
    )

    return [map_jira_ticket(issue) for issue in data["issues"]]


async def fetch_jira_ticket(key: str) -> JiraTicketDetail:

    data = await call_jira_tool(
        "getJiraIssue",
        {
            "issueIdOrKey": key,
        },
    )

    issue = data.get("issue", data)

    ticket = map_jira_ticket(issue)

    return JiraTicketDetail(
        **ticket.model_dump(),
        description=issue["fields"].get("description"),
    )


async def update_jira_description(key: str, description: str) -> dict:
    return await call_jira_tool(
        "editJiraIssue",
        {
            "issueIdOrKey": key,
            "fields": [
                {"id": "description", "value": description},
            ],
        },
    )


async def create_jira_subtask(parent_key: str, summary: str, description: str) -> dict:
    project_key = parent_key.split("-")[0]  # "KAN-5" -> "KAN"

    return await call_jira_tool(
        "createJiraIssue",
        {
            "projectKey": project_key,
            "parent": parent_key,
            "issueType": "Subtask",
            "summary": summary,
            "description": description,
        },
    )


if __name__ == "__main__":
    result = asyncio.run(
        create_jira_subtask(
            "KAN-5", "Test subtask from AI-Tracer", "You can delete this."
        )
    )
    print(result)
