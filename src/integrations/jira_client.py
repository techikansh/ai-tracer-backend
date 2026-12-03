
import asyncio
import os
import json

import httpx2
from mcp import Client
from mcp.client.streamable_http import streamable_http_client

from src.models.ticket import JiraTicket


async def fetch_jira_tickets() -> list[JiraTicket]:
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
                "searchJiraIssuesUsingJql",
                {
                    "cloudId": cloud_id,
                    "jql": "project = KAN ORDER BY created DESC",
                    "maxResults": 10,
                },
            )

            if result.is_error:
                raise RuntimeError(str(result.content))

            payload = json.loads(result.content[0].text)
            issues = payload["data"]["issues"]

            tickets = []

            for issue in issues:
                fields = issue["fields"]

                ticket = JiraTicket(
                    id=issue["id"],
                    key=issue["key"],
                    summary=fields["summary"],
                    status=fields["status"]["name"],
                    priority=(fields.get("priority") or {}).get("name"),
                    assignee=(fields.get("assignee") or {}).get("displayName"),
                    issue_type=fields["issuetype"]["name"],
                )

                tickets.append(ticket)

            return tickets


if __name__ == "__main__":
    tickets = asyncio.run(fetch_jira_tickets())

    for ticket in tickets:
        print(ticket.model_dump_json(indent=2))
