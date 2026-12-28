from datetime import date as Date
from datetime import datetime, time, timedelta, timezone
from typing import Annotated
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, HTTPException, Path, Query
from pydantic import BaseModel, ConfigDict, Field

from api.connector import call_connector
from api.deps import CallerContextDep

router = APIRouter(tags=["agenda"])


class EventTime(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    date: str | None = None
    date_time: str | None = Field(default=None, alias="dateTime")
    time_zone: str | None = Field(default=None, alias="timeZone")


class CalendarEvent(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    summary: str | None = None
    start: EventTime
    end: EventTime
    html_link: str | None = Field(default=None, alias="htmlLink")


class AgendaResponse(BaseModel):
    events: list[CalendarEvent]


class AgendaEventCreate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    summary: str = Field(min_length=1, max_length=200)
    start_time: str = Field(alias="startTime")
    end_time: str = Field(alias="endTime")
    time_zone: str | None = Field(default=None, alias="timeZone")


class AgendaEventUpdate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    summary: str | None = Field(default=None, min_length=1, max_length=200)
    start_time: str | None = Field(default=None, alias="startTime")
    end_time: str | None = Field(default=None, alias="endTime")
    time_zone: str | None = Field(default=None, alias="timeZone")


@router.get("", operation_id="list_agenda", response_model=AgendaResponse)
async def list_agenda(
    context: CallerContextDep,
    time_zone: Annotated[str, Query(alias="timeZone")] = "UTC",
    day: Annotated[Date | None, Query(alias="date")] = None,
) -> AgendaResponse:
    """List events starting today on the primary Google Calendar."""
    try:
        zone = ZoneInfo(time_zone)
    except ZoneInfoNotFoundError as error:
        raise HTTPException(status_code=422, detail="Fuseau horaire invalide.") from error

    day = day or datetime.now(zone).date()
    start = datetime.combine(day, time.min, tzinfo=zone).astimezone(timezone.utc)
    end = datetime.combine(day + timedelta(days=1), time.min, tzinfo=zone).astimezone(timezone.utc)
    data = await call_connector(
        context,
        connector="google_calendar",
        tool="list_events",
        arguments={
            "startTime": start.isoformat(),
            "endTime": end.isoformat(),
            "timeZone": time_zone,
            "orderBy": "startTime",
            "pageSize": 50,
        },
    )
    return AgendaResponse(
        events=[CalendarEvent.model_validate(event) for event in data.get("events") or []]
    )


@router.post("", operation_id="create_agenda_event", response_model=CalendarEvent, status_code=201)
async def create_agenda_event(
    payload: AgendaEventCreate,
    context: CallerContextDep,
) -> CalendarEvent:
    """Create an event directly in Google Calendar."""
    data = await call_connector(
        context,
        connector="google_calendar",
        tool="create_event",
        arguments=payload.model_dump(by_alias=True, exclude_none=True),
    )
    return CalendarEvent.model_validate(data)


@router.patch("/{event_id}", operation_id="update_agenda_event", response_model=CalendarEvent)
async def update_agenda_event(
    event_id: Annotated[str, Path()],
    payload: AgendaEventUpdate,
    context: CallerContextDep,
) -> CalendarEvent:
    """Update an event directly in Google Calendar."""
    arguments = payload.model_dump(by_alias=True, exclude_none=True)
    arguments["eventId"] = event_id
    data = await call_connector(
        context,
        connector="google_calendar",
        tool="update_event",
        arguments=arguments,
    )
    return CalendarEvent.model_validate(data)
