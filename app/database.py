from collections.abc import Generator
from typing import Annotated

from fastapi import Depends
from sqlmodel import Session, SQLModel, create_engine

from app.config import get_settings

settings = get_settings()

# One engine for the whole app; it manages a pool of MySQL connections.
engine = create_engine(
    settings.database_url,
    echo=settings.debug,  # log SQL statements when debug is on
    pool_pre_ping=True,  # drop dead connections (MySQL closes idle ones)
    pool_recycle=3600,  # recycle connections before MySQL's wait_timeout
)


def create_db_and_tables() -> None:
    """Create tables for every SQLModel model imported before this runs."""
    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    """FastAPI dependency: one session per request, closed afterwards."""
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]
