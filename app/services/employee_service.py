from sqlalchemy.orm import Session
from datetime import datetime, timedelta, date, time
from app.repositories.employee_repo import EmployeeRepository


import json
from decimal import Decimal


class EmployeeService:

    def __init__(self,mssql_db: Session, pg_db: Session):
        self.employee_repo = EmployeeRepository(mssql_db, pg_db)

    def crud(self, filter:str, data:list):
        if filter == "ADD":
            return self.employee_repo.add_employee(data)
        elif filter == "UPDATE":
            return self.employee_repo.update_employee(data)
        elif filter == "DISABLE":
            return self.employee_repo.disable_employee(int(data[1]))
        elif filter == "ENABLE":
            return self.employee_repo.enable_employee(int(data[1]))
        else:
            return False, "Invalid query", None
        
    def get_zones(self, login_id: int):
        zones =  self.employee_repo.get_zones(login_id)
        if zones is not None:
            return True, "Zones retrieved successfully", zones
        else:
                return False, "No zones found for the given login_id", None
    
    def view(self, login_id: int, dept_ids: list):
        employees = self.employee_repo.get_employees(dept_ids, login_id)
        if employees is not None:
            return True, "Employees retrieved successfully", employees
        else:
            return False, "No employees found for the given criteria", {}
        
    def get_stations(self,login_id: int):
        stations = self.employee_repo.get_stations(login_id)
        if stations is not None:
            return True, "Stations retrieved successfully", stations
        else:
            return False, "No stations found", {}
        
    def view_by_id(self, emp_id: int):
        emp, data = self.employee_repo.view_by_id(emp_id)
        if emp is not None:
            return True, "Employee retrieved successfully", data
        else:
            return False, "No employee found for the given ID", {}
        
    def add_zone(self, officename: str, polygon: list, loginid: int):
        return self.employee_repo.add_zone(officename, polygon, loginid)



