from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import DeclarativeBase, sessionmaker


def create_session_factory(database_url: str):
    connect_args = {"check_same_thread": False} if database_url.startswith("sqlite") else {}
    engine_kwargs = {"connect_args": connect_args}
    if database_url.startswith("sqlite") and ":memory:" in database_url:
        engine_kwargs["poolclass"] = StaticPool
    engine = create_engine(database_url, **engine_kwargs)
    return sessionmaker(bind=engine, expire_on_commit=False), engine


class Base(DeclarativeBase):
    """Shared SQLAlchemy declarative base."""
