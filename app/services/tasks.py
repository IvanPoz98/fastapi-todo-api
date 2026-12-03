import json
import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.rabbit import publish_task_created
from app.core.config import settings
from app.db.redis import redis_client
from app.models.tasks import TaskORM
from app.schemas.tasks import TaskCreateSchema, TaskSchema, TaskUpdateSchema
from app.repositories.tasks import TaskRepository


logger = logging.getLogger("uvicorn.error")

class TaskNotFoundError(Exception):
    ...


def _tasks_cache_key(user_id: str) -> str:
    return f"tasks:{user_id}"


class TaskService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = TaskRepository(db)
    

    async def list_tasks(self, user_id: str) -> list[TaskSchema]:
        key = _tasks_cache_key(user_id)
        cached = await redis_client.get(key)
        if cached is not None:
            logger.info("tasks cache hit user_id=%s", user_id)
            return [TaskSchema.model_validate(item) for item in json.loads(cached)]

        logger.info('tasks cache miss user_id=%s', user_id)
        tasks = await self.repository.get_all(user_id)
        schemas = [TaskSchema.model_validate(task) for task in tasks]
        payload = [item.model_dump(mode="json") for item in schemas]
        await redis_client.set(key, json.dumps(payload), ex=settings.TASKS_CACHE_TTL_SECONDS)
        return schemas


    async def create_task(self, payload: TaskCreateSchema, user_id: str) -> TaskORM:
        new_task = await self.repository.create(
            task_title=payload.title, 
            task_description=payload.description,
            user_id=user_id
        )
        await self.db.commit()
        await redis_client.delete(_tasks_cache_key(user_id))
        try:
            await publish_task_created(new_task.id)
        except Exception:
            logger.exception("task saved, but the event was not published task_id=%s", new_task.id)
        return new_task


    async def update_task(self, task_id: str, payload: TaskUpdateSchema, user_id: str) -> TaskORM:
        update_task = await self.repository.get_by_id(
            task_id=task_id
        )

        if update_task is None or update_task.user_id != user_id:
            raise TaskNotFoundError()


        if payload.title is not None:
            update_task.title =  payload.title
        if payload.completed is not None:
            update_task.completed = payload.completed
        if payload.description is not None: 
            update_task.description = payload.description

        await self.db.commit()
        await redis_client.delete(_tasks_cache_key(user_id))
        return update_task


    async def delete_task(self, task_id: str, user_id: str) -> None:
        del_task = await self.repository.get_by_id(task_id=task_id)
        if del_task is None or del_task.user_id != user_id:
            raise TaskNotFoundError()

        await self.repository.delete(task=del_task)
        await self.db.commit()
        await redis_client.delete(_tasks_cache_key(user_id))