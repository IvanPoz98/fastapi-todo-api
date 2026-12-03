from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.db.redis import redis_client

from app.core.config import settings
from app.db.session import engine
from app.api.routers.tasks import router as task_router
from app.api.routers.auth import router as auth_router

@asynccontextmanager
async def lifespan(_: FastAPI):
    await redis_client.ping()
    yield
    await redis_client.aclose()
    await engine.dispose()

app = FastAPI(lifespan=lifespan, title="Todo API")
app.include_router(task_router)
app.include_router(auth_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=['*'],
    allow_headers=['*']
)