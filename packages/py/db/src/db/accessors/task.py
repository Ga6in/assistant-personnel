from uuid import UUID

from sqlalchemy import text
from sqlmodel import select

from db.engine import get_session_maker
from db.models.task import Task, utc_now


async def list_tasks(owner_id: str) -> list[Task]:
    async with get_session_maker()() as session:
        result = await session.execute(
            select(Task)
            .where(Task.owner_id == owner_id)
            .order_by(text("created_at"))
        )
        return list(result.scalars().all())


async def create_task(owner_id: str, title: str) -> Task:
    task = Task(owner_id=owner_id, title=title)
    async with get_session_maker()() as session:
        session.add(task)
        await session.commit()
        await session.refresh(task)
        return task


async def update_task(
    owner_id: str,
    task_id: UUID,
    *,
    title: str | None = None,
    completed: bool | None = None,
) -> Task | None:
    async with get_session_maker()() as session:
        task = await session.get(Task, task_id)
        if task is None or task.owner_id != owner_id:
            return None
        if title is not None:
            task.title = title
        if completed is not None:
            task.completed = completed
        task.updated_at = utc_now()
        session.add(task)
        await session.commit()
        await session.refresh(task)
        return task


async def delete_task(owner_id: str, task_id: UUID) -> bool:
    async with get_session_maker()() as session:
        task = await session.get(Task, task_id)
        if task is None or task.owner_id != owner_id:
            return False
        await session.delete(task)
        await session.commit()
        return True
