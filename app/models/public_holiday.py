from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Date
from app.db.postgres import Base_pg
from app.db.sqlserver import Base_sql


class public_holiday(Base_pg):
     __tablename__ = 'public_holidays'

     id = Column("id", Integer, primary_key=True)
     name = Column("name", String, nullable=True)
     date = Column("date", Date, nullable=True)
