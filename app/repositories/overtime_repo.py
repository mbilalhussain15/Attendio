from datetime import datetime
from sqlalchemy.orm import Session
from app.models.overtime import Overtime
from app.models.application_status import ApplicationStatus


class OvertimeRepository:
    def __init__(self, mssql_db, pg_db):
        self.mssql_db = mssql_db
        self.pg_db = pg_db

    def add(self, overtime: Overtime):
        self.pg_db.add(overtime)
        self.pg_db.commit()
        
        if overtime.id:
            return True
        return False


    def view(self, emp_id: int):
        return (self.pg_db.query(Overtime, ApplicationStatus.status)
            .join(ApplicationStatus, Overtime.status == ApplicationStatus.id)
            .filter(Overtime.emp_id == emp_id).all())
    
    def get_overtime(self, date, emp_id):
        return self.pg_db.query(Overtime).filter(
            Overtime.overtime_date == date,
            Overtime.emp_id == emp_id
        ).first()
        