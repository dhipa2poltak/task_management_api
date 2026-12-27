"""FastAPI application factory."""

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.config import settings
from app.domain.exceptions import AuthenticationError, ConflictError, NotFoundError, ValidationError
from app.presentation.api.v1.routers.auth import router as auth_router
from app.presentation.api.v1.routers.tasks import router as tasks_router


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        debug=settings.DEBUG,
        openapi_url="/openapi.json",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    app.include_router(auth_router)
    app.include_router(tasks_router)

    @app.get("/", tags=["health"])
    def root():
        return {
            "name": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "status": "running",
        }

    @app.exception_handler(NotFoundError)
    async def not_found_handler(request, exc: NotFoundError):
        return JSONResponse(
            status_code=404,
            content={"detail": f"{exc.resource} '{exc.identifier}' not found"},
        )

    @app.exception_handler(ConflictError)
    async def conflict_handler(request, exc: ConflictError):
        return JSONResponse(
            status_code=409,
            content={"detail": exc.args[0]},
        )

    @app.exception_handler(ValidationError)
    async def validation_handler(request, exc: ValidationError):
        return JSONResponse(
            status_code=400,
            content={"detail": exc.args[0]},
        )

    @app.exception_handler(AuthenticationError)
    async def authentication_handler(request, exc: AuthenticationError):
        return JSONResponse(
            status_code=401,
            content={"detail": exc.args[0]},
            headers={"WWW-Authenticate": "Bearer"},
        )

    return app


app = create_app()


def main():
    """CLI entry point to run the development server."""
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
    )


if __name__ == "__main__":
    main()