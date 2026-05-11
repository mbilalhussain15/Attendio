from app.models.attendance import point_deduction


from sqlalchemy import text, func
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime, date
from decimal import Decimal


class PointDeductionRepository:
    def __init__(self, mssql_db, pg_db):
        self.mssql_db = mssql_db
        self.pg_db = pg_db

    def update_point_deduction(self, emp_id: int, late_hours: int, max_working_hours: int, point_deduction_percent: int):
        data = self.pg_db.query(point_deduction).filter(point_deduction.emp_id == emp_id).first()
        if data:
            data.late_hours = late_hours
            data.max_working_hours = max_working_hours
            data.point_deduction_percent = point_deduction_percent

            self.pg_db.commit()
            return True
        else:
            return False
        
    def view_point_deductions(self):
        data = self.pg_db.query(point_deduction).all()
        result = {}
        for item in data:
            result[item.emp_id] = {
                "emp_id": item.emp_id,
                "late_hours": item.late_hours,
                "max_working_hours": item.max_working_hours,
                "point_deduction_percent": item.point_deduction_percent
            }
        return result
    
    def get_point_deduction(self, emp_id: int):
        return self.pg_db.query(point_deduction).filter(point_deduction.emp_id == emp_id).first()
