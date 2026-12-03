from fastapi import APIRouter

from src.integrations.jira_client import (
    fetch_jira_ticket,
    fetch_jira_tickets,
)
from src.models.ticket import (
    JiraTicket,
    JiraTicketDetail,
)

router = APIRouter(prefix="/tickets", tags=["Tickets"])


@router.get("")
async def get_tickets() -> list[JiraTicket]:
    return await fetch_jira_tickets()


@router.get("/{key}")
async def get_ticket(key: str) -> JiraTicketDetail:
    return await fetch_jira_ticket(key)
