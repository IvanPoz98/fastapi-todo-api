import aio_pika

from app.core.config import settings


async def publish_task_created(task_id: str) -> None:
    connection = await aio_pika.connect_robust(settings.RABBITMQ_URL)
    async with connection:
        channel = await connection.channel()
        await channel.declare_queue("task_created", durable=True)
        await channel.default_exchange.publish(
            aio_pika.Message(body=f"task created: {task_id}".encode()),
            routing_key="task_created",
        )