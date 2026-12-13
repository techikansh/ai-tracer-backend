from typing import NotRequired, TypedDict

from src.models.gap_analysis import GapAnalysis
from src.models.requirements import RefinedRequirements
from src.models.review import ReviewDecision
from src.models.test_case import GeneratedTests
from src.models.ticket import JiraTicketDetail


class WorkflowState(TypedDict):
    ticket: JiraTicketDetail
    requirements: NotRequired[RefinedRequirements]
    tests: NotRequired[GeneratedTests]
    gaps: NotRequired[GapAnalysis]
    requirements_approved: NotRequired[bool]
    tests_approved: NotRequired[bool]

    requirements_review: NotRequired[ReviewDecision]
    tests_review: NotRequired[ReviewDecision]
    final_review: NotRequired[ReviewDecision]
