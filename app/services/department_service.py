from sqlalchemy.orm import Session
from datetime import datetime, timedelta, date, time
from app.repositories.attendance_repo import AttendanceRepository
from app.repositories.user_repo import UserRepository
from app.repositories.department_repo import DepartmentRepository
from app.models.attendance import Attendance, Meeting, point_deduction
from app.utils.functions import is_point_in_polygon, notifications,format_timedelta, format_timedelta_h_m, parse_shift_time
import json
from decimal import Decimal


class DepartmentService:
    def __init__(self,mssql_db: Session, pg_db: Session):
        self.depart_repo = DepartmentRepository(mssql_db, pg_db)
        self.user_repo = UserRepository(mssql_db, pg_db)

    def departments(self,login_id:int):
        departments = self.depart_repo.departments(login_id)
        if departments is not None:
            return True, "Departments retrieved successfully", departments
        else:
            return False, "No departments found", {}
        
    def add_department(self, dep_name:str, login_id:int):
        success, message, data = self.depart_repo.add_department(dep_name, login_id)
        return success, message, data

    