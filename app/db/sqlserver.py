from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings

Base_sql = declarative_base()

mssql_engine = create_engine(
    settings.SQLSERVER_URL,
    pool_pre_ping=True
)

SqlServerSession = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=mssql_engine
)

def get_mssql_db():
    db = SqlServerSession()
    try:
        yield db
    finally:
        db.close()
