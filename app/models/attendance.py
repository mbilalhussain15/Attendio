from sqlalchemy import Column, Text, Integer, String, Boolean, DateTime, Time, Date,Interval,Numeric,ForeignKey,LargeBinary
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import relationship
from app.db.postgres import Base_pg
from app.db.sqlserver import Base_sql
from datetime import datetime


class Attendance(Base_pg):
    __tablename__ = 'attendance'

    id = Column("id", Integer, primary_key=True)
    emp_id = Column("emp_code", Integer, nullable=False)
    check_in = Column("check_in", DateTime, nullable=True)
    check_out = Column("check_out", DateTime, nullable=True)
    date = Column("date", Date, nullable=True)
    status = Column("status", String, nullable=True)
    working_hours = Column("working_hours", Interval, nullable=True)
    is_manual_in = Column("is_manual_in", Boolean, nullable=True)
    is_manual_out = Column("is_manual_out", Boolean, nullable=True)
    coordinates_in = Column("coordinates_in",ARRAY(String), nullable=True)
    coordinates_out = Column("coordinates_out",ARRAY(String), nullable=True)
    points = Column("points", Integer, default=0, nullable=True)
    is_meeting = Column("is_meeting", Boolean,default=False, nullable=True)
    shift = Column("shift", String, nullable=True)
    early_out = Column("early_out", Boolean, nullable=True)
    is_meeting_out = Column("is_meeting_out", Boolean, default=False, nullable=True)
    actual_w_h = Column("actual_working_hours", Interval, nullable=True)


class AttendanceImages(Base_pg):
    __tablename__ = 'attendance_images'

    attendance_images_id = Column("attendance_images_id", Integer, primary_key=True)    
    attendance_id = Column(
        "attendance_id",
        Integer,
        ForeignKey("attendance.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    check_in_image = Column("check_in_image", LargeBinary, nullable=True)
    check_out_image = Column("check_out_image", LargeBinary, nullable=True)
    creation_date = Column(
        "creation_date",
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )
    # Relationship
    attendance = relationship("Attendance", backref="attendance_images")

class Meeting(Base_pg):

    __tablename__ = 'meetings'

    id = Column("id", Integer, primary_key=True)
    emp_id = Column("emp_code", Integer, nullable=False)
    attendance_id= Column("attendance_id", Integer, nullable=True)
    meeting_location = Column("meeting_location", String, nullable=True)
    latitude = Column(Numeric(10, 7), nullable=True)
    longitude = Column(Numeric(10, 7), nullable=True)
    creation_at = Column("created_at", DateTime,default=datetime.now(), nullable=True)

class point_deduction(Base_pg):

    __tablename__ = 'attendance_point_deduction_process'

    id = Column("attendance_point_deduction_process_id", Integer, primary_key=True)
    emp_id = Column("emp_code", Integer, nullable=False)
    late_hours= Column("late_hours", Integer, nullable=True)
    max_working_hours = Column("max_working_hours", String, nullable=True)
    point_deduction_percent = Column("point_deduction_percent", Integer, nullable=True)
    created_at = Column("created_at", DateTime,default=datetime.now(), nullable=True)
    modified_at = Column("modified_at", DateTime,default=datetime.now(), nullable=True)

class Accuracy(Base_pg):

    __tablename__ = 'attendance_accuracy'

    att_id = Column("att_id", Integer, primary_key=True)
    accuracy = Column("accuracy", Numeric, nullable=False)

class AttendanceDeductionReason(Base_pg):
    __tablename__ = 'attendance_deduction_reason'

    deduction_id = Column("deduction_id", Integer, primary_key=True)
    attendance_id = Column("attendance_id", Integer, nullable=False)
    reason_text   = Column(Text,    nullable=False)

class Blacklist(Base_pg):
    __tablename__ = 'app_blacklist'

    id = Column("blacklistid", Integer, primary_key=True)
    emp_id = Column("emp_code", Integer, nullable=False)
    created_at = Column("creation_date", DateTime,default=datetime.now(), nullable=True)
