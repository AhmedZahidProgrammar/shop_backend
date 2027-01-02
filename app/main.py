import traceback
from collections.abc import Mapping
from typing import Annotated

from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from sqlmodel import text
from starlette.exceptions import HTTPException as StarletteHTTPException

# Load every model so SQLAlchemy can resolve relationships between them.
# Tables are created and changed by Alembic migrations, not by the app.
from app import models  # noqa: F401
from app.config import Settings, get_settings
from app.database import SessionDep
from app.routers import auth, shop_category, user
from app.schemas.error_response import ErrorResponse

app = FastAPI()

app.include_router(auth.router)
app.include_router(user.router)
app.include_router(shop_category.router)


@app.get("/info")
def info(settings: Annotated[Settings, Depends(get_settings)]):
    return {
        "app_name": settings.app_name,
        "debug": settings.debug,
        "database_url": settings.database_url,
    }


@app.get("/health/db")
def db_health(session: SessionDep):
    session.connection().execute(text("SELECT 1"))
    return {"database": "ok"}


def get_stacktrace(exc: Exception) -> list[str] | None:
    """Return the traceback lines in debug mode only; never expose them in production."""
    if not get_settings().debug:
        return None
    lines = traceback.format_exception(type(exc), exc, exc.__traceback__)
    return [line.rstrip() for chunk in lines for line in chunk.splitlines()]


def error_json(
    exc: Exception,
    status_code: int,
    message: str,
    headers: Mapping[str, str] | None = None,
) -> JSONResponse:
    body = ErrorResponse(
        message=message,
        status_code=status_code,
        stacktrace=get_stacktrace(exc),
    )
    return JSONResponse(
        status_code=status_code,
        content=body.model_dump(exclude_none=True),
        headers=headers,
    )


# Registered for Starlette's HTTPException, which FastAPI's HTTPException extends,
# so routing errors (404 unknown URL, 405 wrong method) get the same shape too.
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return error_json(exc, exc.status_code, str(exc.detail), exc.headers)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    return error_json(exc, 500, "Internal server error")
