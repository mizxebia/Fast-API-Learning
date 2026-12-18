from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # Startup: DB pools, Redis, HTTP clients will be initialized here later.
    yield
    # Shutdown: clean up resources here.


def create_app() -> FastAPI:
    application = FastAPI(
        title="PulseDoc API",
        version="0.1.0",
        lifespan=lifespan,
    )

    @application.get("/health/live", tags=["health"])
    async def health_live() -> dict[str, str]:
        return {"status": "ok"}

    return application


app = create_app()