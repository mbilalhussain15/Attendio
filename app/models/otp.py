from sqlalchemy import Column, Integer, String, Boolean, DateTime
from app.db.postgres import Base_pg
from app.db.sqlserver import Base_sql






class OTP(Base_pg):
    __tablename__ = "otp_codes"

    id = Column("id", Integer, primary_key=True)
    otp = Column("otp", String, nullable=False)
    creation_time = Column("creation_time", DateTime, nullable=False)
    expiry_time = Column("expiry_time", DateTime, nullable=False)
    device_id = Column("device_id", String, nullable=False)


class Messages(Base_sql):
 
    __tablename__ = "Messages"
    
    id = Column("m_Id", Integer, primary_key=True)
    sms = Column("SMS", String, nullable=False)
    number = Column("Number", String, nullable=False)
    status = Column("Status", Integer, default=0)
    scheduled_date = Column("ScheduledDate", DateTime, nullable=False)
    entry_date = Column("EntryDate", DateTime, nullable=False)

class OTPLog(Base_pg):
    __tablename__ = "Messages"

    id = Column("M_ID", Integer, primary_key=True)
    number = Column("Number", String, nullable=False)
    sms = Column("Message", String, nullable=False)



