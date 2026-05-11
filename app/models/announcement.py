from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Date,Interval,Numeric
from sqlalchemy.dialects.postgresql import ARRAY
from app.db.postgres import Base_pg
from app.db.sqlserver import Base_sql
from datetime import datetime


class hr_announcement(Base_pg):

    __tablename__ = 'hr_announcement'

    id = Column("announcement_id", Integer, primary_key=True)
    subject = Column("subject", String, nullable=False)
    message = Column("message", String, nullable=True)
    created_date = Column("created_date", DateTime, nullable=True)
    sent_date = Column("sent_date", DateTime, nullable=True)
    login_id = Column("login_id", Integer, nullable=False)

class hr_announcement_emp(Base_pg):

    __tablename__ = 'hr_announcement_emp'

    id = Column("hr_announcement_emp_id",Integer, primary_key=True)
    announcement_id = Column("announcement_id", Integer, nullable=False)
    emp_id = Column("emp_code", Integer, nullable=False)
