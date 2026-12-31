from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI
from sqlmodel import text

from app.config import Settings, get_settings
from app.database import SessionDep, create_db_and_tables

# Import every model so its table is registered before create_all runs.
from app.models import item, item_category, shop, shop_category, stock_log, users  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(lifespan=lifespan)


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
