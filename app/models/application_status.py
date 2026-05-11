from sqlalchemy import Column, Text, Integer, String, Boolean, DateTime, Time, Date,Interval,Numeric
from sqlalchemy.dialects.postgresql import ARRAY
from app.db.postgres import Base_pg
from app.db.sqlserver import Base_sql
from datetime import datetime


class ApplicationStatus(Base_pg):
    __tablename__ = 'application_status'

    id = Column("id", Integer, primary_key=True)
    status = Column("status", String, nullable=False)
    