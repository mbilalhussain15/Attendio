from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Date,Interval,Numeric
from app.db.postgres import Base_pg
from app.db.sqlserver import Base_sql
from datetime import datetime

class LeaveType(Base_pg):
    
    __tablename__ = 'leave_type'

    id = Column("leave_type_id", Integer, primary_key=True)
    leave_type = Column("leave_type_name", String, nullable=False)

class LeaveAllocation(Base_pg):
    
    __tablename__ = 'emp_leave_allocation'

    id = Column("allocation_id",Integer, primary_key=True)
    emp_id = Column("emp_code",Integer, nullable=False)
    year = Column(Integer, nullable=False)
    casual_count = Column(Integer, nullable=False)
    sick_count = Column(Integer, nullable=False)
    taken_count = Column(Integer, nullable=False)


class Leave(Base_pg):
    
    __tablename__ = 'emp_leave'

    id = Column("leave_id",Integer, primary_key=True)
    emp_id = Column("emp_code",Integer, nullable=False)
    leave_type_id = Column(Integer, nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    total_days = Column(Integer, nullable=False)
    reason = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.now())
    leave_status = Column(Integer, nullable=False)