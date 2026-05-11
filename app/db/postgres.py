from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings

Base_pg = declarative_base()

pg_engine  = create_engine(
    settings.POSTGRES_URL,
    pool_pre_ping=True
)

PostgresSession = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=pg_engine 
)


def get_pg_db():
    db = PostgresSession()
    try:
        yield db
    finally:
        db.close()

def get_pg_session():
    return PostgresSession()