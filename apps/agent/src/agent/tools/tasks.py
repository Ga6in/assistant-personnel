from typing import Annotated

from pydantic import BaseModel
from mistralai import agents

from db.accessors.task import list_tasks


class TaskOwner(agents.SessionInput):
    input_id = "assistant.task_owner"
    owner_id: str


class TaskItem(BaseModel):
    id: str
    title: str
    completed: bool


@agents.tool
async def list_my_tasks(
    owner: Annotated[TaskOwner, agents.Depends()],
) -> list[TaskItem]:
    """List the signed-in user's tasks."""
    tasks = await list_tasks(owner.owner_id)
    return [
        TaskItem(id=str(task.id), title=task.title, completed=task.completed)
        for task in tasks
    ]


tool = list_my_tasks
