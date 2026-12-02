from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from vehicle_api.settings import DATABASE_URL

is_sqlite_database = DATABASE_URL.startswith("sqlite")

sqlite_connection_options = {"check_same_thread": False} if is_sqlite_database else {}

database_engine = create_engine(DATABASE_URL, connect_args=sqlite_connection_options)

open_database_session = sessionmaker(bind=database_engine, autoflush=False)


class Base(DeclarativeBase):
    pass


def get_db() -> Iterator[Session]:
    database_session = open_database_session()
    try:
        yield database_session
    finally:
        database_session.close()
