from contextlib import asynccontextmanager
from typing import Annotated

# Import every model so its table is registered before create_all runs.
import models.item_category  # noqa: F401
import models.item  # noqa: F401
import models.stock_log  # noqa: F401
import models.shop  # noqa: F401
import models.shop_category  # noqa: F401
import models.users  # noqa: F401
from config import Settings, get_settings
from database import SessionDep, create_db_and_tables
from fastapi import Depends, FastAPI
from sqlmodel import text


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
