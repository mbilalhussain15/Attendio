from datetime import datetime
from sqlalchemy.orm import Session
from app.models.otp import OTP, Messages, OTPLog


class OTPRepository:
    def __init__(self, mssql_db, pg_db):
        self.mssql_db = mssql_db
        self.pg_db = pg_db

    def create(self, device_id: str, otp: str, expires_at):
        obj = OTP(
            device_id=device_id,
            otp=otp,
            expiry_time=expires_at,
            creation_time=datetime.now()
        )
        self.pg_db.add(obj)
        self.pg_db.commit()

    def get_valid(self, device_id: str, otp: str):
        print(datetime.now())
        return (
            self.pg_db.query(OTP)
            .filter(
                OTP.device_id == device_id,
                OTP.otp == otp,
                OTP.expiry_time > datetime.now()
            )
            .first()
        )

    def mark_used(self, otp_obj: OTP):
        otp_obj.is_used = True
        self.pg_db.commit()

class MessageRepository:
    def __init__(self, mssql_db, pg_db):
        self.mssql_db = mssql_db
        self.pg_db = pg_db

    def create(self, sms: str, number: str, scheduled_date: str):
        msg = Messages(
            sms=sms,
            number=number,
            scheduled_date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            entry_date=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        self.mssql_db.add(msg)
        self.mssql_db.commit()

    # def create_otp_log(self,sms: str, number: str):
    #     msg = OTPLog(
    #         sms=sms,
    #         number=number,
          
    #     )
    #     self.pg_db.add(msg)
    #     self.pg_db.commit()