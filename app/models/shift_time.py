from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Date
from app.db.postgres import Base_pg
from app.db.sqlserver import Base_sql


class shift_time(Base_pg):
     __tablename__ = 'vw_employee_today_shift'

     emp_id = Column("emp_code", Integer, primary_key=True)
     shift_start = Column("shift_start", DateTime, nullable=True)
     shift_end = Column("shift_end", DateTime, nullable=True)
     # shift_day = Column("shift_day", String, nullable=True)
     # creation_date = Column("creationdate", DateTime, nullable=True)
     # modification_date = Column("modificationdate", DateTime, nullable=True)
     # creation_by = Column("creationby", Integer, nullable=True)
     # modified_by = Column("modificationby", Integer, nullable=True)
     assigned_shift = Column("assignedshift", String, nullable=True)
     # shift_saturday = Column("shift_saturday", String, nullable=True)
     shift_type = Column("shift_type", String, nullable=True)
     working_hours = Column("working_hours", Integer, nullable=True)
     is_off = Column("is_off", Boolean, nullable=True)


class shift_time_table(Base_pg):
     __tablename__ = 'shift_time'

     emp_id = Column("employee_id", Integer, primary_key=True)
     shift_start = Column("shift_start", DateTime, nullable=True)
     shift_end = Column("shift_end", DateTime, nullable=True)
     creation_date = Column("creationdate", DateTime, nullable=True)
     modification_date = Column("modificationdate", DateTime, nullable=True)
     creation_by = Column("creationby", Integer, nullable=True)
     modified_by = Column("modificationby", Integer, nullable=True)
     assigned_shift = Column("assignedshift", String, nullable=True)
     shift_saturday = Column("shift_saturday", String, nullable=True)

class shift_weekly_schedules(Base_pg):

     __tablename__ = 'employee_shift_schedule'

     id = Column("employee_shift_schedule_id", Integer, primary_key=True)
     emp_id = Column("emp_code", Integer, primary_key=True)
     shift_start = Column("shift_start", DateTime, nullable=True)
     shift_end = Column("shift_end", DateTime, nullable=True)
     creation_date = Column("created_at", DateTime, nullable=True)
     modification_date = Column("updated_at", DateTime, nullable=True)
     is_off = Column("is_off", Boolean, nullable=True)
     day_of_week = Column("day_of_week", Integer, nullable=True)
     assigned_shift = Column("assignedshift", String, nullable=True)
     updated_by = Column("updated_by", Integer,nullable=True)

class shift_time_schedules(Base_pg):

     __tablename__ = 'shift_schedule'

     id = Column("id", Integer, primary_key=True, autoincrement=True)
     emp_id = Column("emp_code", Integer, primary_key=True)
     shift_start = Column("shift_start", DateTime, nullable=True)
     shift_end = Column("shift_end", DateTime, nullable=True)
     creation_date = Column("created_at", DateTime, nullable=True)
     modification_date = Column("updated_at", DateTime, nullable=True)
     effective_from = Column("effective_from", Date, nullable=True)
     effective_to = Column("effective_to", Date, nullable=True)
     assigned_shift = Column("shift_label", String, nullable=True)
     updated_by = Column("updated_by", Integer,nullable=True)


# class Zones(Base_pg):
#      __tablename__ = 'officezone'

#      zone_id = Column("officezoneid", Integer, primary_key=True)
#      office_name = Column("officename", String, nullable=False)
#      polygon = Column("polygon", String, nullable=False)
#      login_id = Column("loginid", Integer, nullable=False)