from typing import Annotated

from fastapi import Depends, FastAPI
from sqlmodel import text

# Load every model so SQLAlchemy can resolve relationships between them.
# Tables are created and changed by Alembic migrations, not by the app.
from app import models  # noqa: F401
from app.config import Settings, get_settings
from app.database import SessionDep
from app.routers import auth
app = FastAPI()

app.include_router(auth.router)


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
