from datetime import datetime
from sqlalchemy.orm import Session
from app.models.public_holiday import public_holiday

class PublicHolidayRepository:
    def __init__(self, mssql_db: Session, pg_db: Session):
        self.mssql_db = mssql_db
        self.pg_db = pg_db

    def add(self, name: str, date: str):
        try:
            new_holiday = public_holiday(name=name, date=datetime.strptime(date, "%Y-%m-%d").date())
            self.pg_db.add(new_holiday)
            self.pg_db.commit()
            self.pg_db.refresh(new_holiday)
            return new_holiday
        except Exception as e:
            self.pg_db.rollback()
            raise e
        
    def get_by_id(self, id: int):
        return self.pg_db.query(public_holiday).filter(public_holiday.id == id).first()
    
    def update(self, holiday: public_holiday):
        try:
            self.pg_db.commit()
            self.pg_db.refresh(holiday)
            return holiday
        except Exception as e:
            self.pg_db.rollback()
            raise e
        
    def delete(self, holiday: public_holiday):
        try:
            self.pg_db.delete(holiday)
            self.pg_db.commit()
        except Exception as e:
            self.pg_db.rollback()
            raise e
        
    def get_all(self):
        return self.pg_db.query(public_holiday).all()

