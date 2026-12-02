from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from app.core.config import settings

is_sqlite = settings.db_url.startswith("sqlite")
connection_args = {"check_same_thread": False} if is_sqlite else {}
engine = create_engine(settings.db_url, connect_args=connection_args)

@event.listens_for(engine, "connect")
def enable_sqlite_foreign_keys(db_api_connection, _):
    if is_sqlite:
        cursor = db_api_connection.cursor()
        try:
            cursor.execute("PRAGMA foreign_keys=ON")
        finally:
            cursor.close()

SessionLocal = sessionmaker(bind=engine, autoflush=True, autocommit=False)

class Base(DeclarativeBase):
    pass

def get_database():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()