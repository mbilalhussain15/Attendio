from sqlalchemy import ARRAY, Date, Column, Integer, String, Boolean, DateTime
from app.db.postgres import Base_pg
from app.db.sqlserver import Base_sql


class Overtime(Base_pg):
    __tablename__ = "overtime"

    id = Column("overtimeid", Integer, primary_key=True, index=True)
    emp_id = Column("emp_code",Integer, nullable=False)
    overtime_date = Column(Date, nullable=False)
    check_in = Column(DateTime, nullable=False)
    check_out = Column(DateTime, nullable=False)
    status = Column(Integer, nullable=False)
    approved_by = Column(Integer, nullable=True)
    approved_at = Column(DateTime, nullable=True)
    remarks = Column(String, nullable=True)
    created_at = Column(DateTime, nullable=False)
    updated_at = Column(DateTime, nullable=False)
    reason = Column(String, nullable=True)
    coordinates = Column(ARRAY(String), nullable=True)
