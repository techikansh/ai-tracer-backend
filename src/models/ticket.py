from pydantic import BaseModel


class JiraTicket(BaseModel):
    id: str
    key: str
    summary: str
    status: str
    priority: str | None = None
    assignee: str | None = None
    issue_type: str


class JiraTicketDetail(JiraTicket):
    description: str | dict | None = None
