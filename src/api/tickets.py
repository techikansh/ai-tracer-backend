from fastapi import APIRouter

from src.integrations.jira_client import fetch_jira_tickets
from src.models.ticket import JiraTicket


router = APIRouter(
    prefix="/tickets",
    tags=["Tickets"]
)


@router.get("")
async def get_tickets() -> list[JiraTicket]:
    return await fetch_jira_tickets()