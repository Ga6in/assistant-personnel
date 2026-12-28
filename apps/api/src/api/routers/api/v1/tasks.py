from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, HTTPException, Path
from pydantic import BaseModel, ConfigDict, Field

from api.deps import CallerContextDep
from db.accessors import task as task_store
from db.models.task import Task

router = APIRouter(tags=["tasks"])


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    completed: bool | None = None


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    completed: bool
    created_at: datetime
    updated_at: datetime


@router.get("", operation_id="list_tasks", response_model=list[TaskResponse])
async def list_tasks(context: CallerContextDep) -> list[Task]:
    """List the signed-in user's tasks."""
    return await task_store.list_tasks(context.owner_id)


@router.post("", operation_id="create_task", response_model=TaskResponse, status_code=201)
async def create_task(payload: TaskCreate, context: CallerContextDep) -> Task:
    """Create a task for the signed-in user."""
    return await task_store.create_task(context.owner_id, payload.title)


@router.patch("/{task_id}", operation_id="update_task", response_model=TaskResponse)
async def update_task(
    task_id: Annotated[UUID, Path()],
    payload: TaskUpdate,
    context: CallerContextDep,
) -> Task:
    """Update a task title or completion state."""
    task = await task_store.update_task(
        context.owner_id,
        task_id,
        title=payload.title,
        completed=payload.completed,
    )
    if task is None:
        raise HTTPException(status_code=404, detail="Tâche introuvable.")
    return task


@router.delete("/{task_id}", operation_id="delete_task")
async def delete_task(
    task_id: Annotated[UUID, Path()],
    context: CallerContextDep,
) -> dict[str, bool]:
    """Delete a task."""
    deleted = await task_store.delete_task(context.owner_id, task_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Tâche introuvable.")
    return {"deleted": True}
