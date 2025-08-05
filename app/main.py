from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.container import Container
from app.infrastructure.database.connection import init_database
from app.presentation.api.auth import auth_router
from app.presentation.api.tasks import tasks_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_database()
    yield


def create_app() -> FastAPI:
    container = Container()
    container.wire(modules=[
        "app.presentation.api.auth",
        "app.presentation.api.tasks"
    ])
    
    app = FastAPI(
        title="Task Management API",
        description="A task management system",
        version="1.0.0",
        lifespan=lifespan
    )
    
    app.container = container
    
    app.include_router(auth_router, prefix="/api/v1")
    app.include_router(tasks_router, prefix="/api/v1")
    
    @app.get("/health")
    async def health():
        return {"status": "ok"}
    
    return app


app = create_app()