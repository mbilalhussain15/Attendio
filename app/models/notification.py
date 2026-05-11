from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Date,Interval,Numeric
from app.db.postgres import Base_pg
from app.db.sqlserver import Base_sql
from datetime import datetime


class Notification(Base_pg):
    __tablename__ = 'notification_log'

    id = Column("notification_id", Integer, primary_key=True)
    emp_id = Column("emp_code", Integer, nullable=False)
    sent_date = Column("sent_date", DateTime, nullable=True)
    title = Column("title", String, nullable=True)
    body = Column("body", String, nullable=True)
    response = Column("response", String, nullable=True)


class LocationSession(Base_pg):


    __tablename__ = 'track_location_session'

    id = Column("id", Integer, primary_key=True)
    status = Column("status", String, nullable=True)
    emp_id = Column("emp_id", Integer, nullable=False)
    started_at = Column("started_at", DateTime, nullable=True)
    ended_at = Column("ended_at", DateTime, nullable=True)
    last_notification = Column("last_notification", DateTime, nullable=True)
    stop_reason = Column("stop_reason", String, nullable=True)


