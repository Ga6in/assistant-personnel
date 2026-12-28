from typing import Annotated

from fastapi import APIRouter, Query
from pydantic import BaseModel

from api.connector import call_connector
from api.deps import CallerContextDep

router = APIRouter(tags=["emails"])


class EmailSummary(BaseModel):
    id: str
    sender: str
    subject: str
    date: str | None = None


@router.get("", operation_id="list_emails", response_model=list[EmailSummary])
async def list_emails(
    context: CallerContextDep,
    query: Annotated[str, Query()] = "in:inbox",
    page_size: Annotated[int, Query(alias="pageSize", ge=1, le=10)] = 5,
) -> list[EmailSummary]:
    """List recent inbox threads with sender and subject only."""
    data = await call_connector(
        context,
        connector="gmail",
        tool="search_threads",
        arguments={"query": query, "pageSize": page_size},
    )
    emails: list[EmailSummary] = []
    for thread in data.get("threads") or []:
        messages = thread.get("messages") or []
        if not messages:
            continue
        message = messages[-1]
        thread_id = thread.get("id") or message.get("id")
        if not thread_id:
            continue
        emails.append(
            EmailSummary(
                id=thread_id,
                sender=message.get("sender") or "Expéditeur inconnu",
                subject=message.get("subject") or "(sans sujet)",
                date=message.get("date"),
            )
        )
    return emails
