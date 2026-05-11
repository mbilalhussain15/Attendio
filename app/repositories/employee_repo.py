from app.models.user import Employee, Department, CorporateLogin
# from app.models.shift_time import Zones
from app.models.zone import Zones
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime, date, timedelta
from decimal import Decimal
from sqlalchemy.dialects.postgresql import insert

class EmployeeRepository:

    def __init__(self, mssql_db, pg_db):
        self.mssql_db = mssql_db
        self.pg_db = pg_db

    def add_employee(self, data: list):
        try:
            emp = Employee(
                emp_name=data[0],
                emp_contact=data[2],
                emp_id=int(data[1]),
                emp_station=data[4],
                dept_id=data[3],
                emp_cnic=data[6],
                login_id=data[7],
                zone_id=data[8],
                status=3
            )
            self.pg_db.add(emp)
            self.pg_db.commit()
            self.pg_db.refresh(emp)
            return True, "Employee added successfully", {"emp_id": emp.emp_id}
        except SQLAlchemyError as e:
            self.pg_db.rollback()
            return False, f"Error adding employee: {str(e)}", None

    def update_employee(self, data: list):
        try:
            emp = self.pg_db.query(Employee).filter(Employee.id == int(data[9])).first()
            if not emp:
                return False, "Employee not found", None

            emp.emp_name = data[0]
            emp.emp_contact = data[2]
            emp.emp_id = int(data[1])
            emp.emp_station = data[4]
            emp.dept_id = data[3]
            emp.emp_cnic = data[6]
            emp.login_id = data[7]
            emp.zone_id = data[8]

            self.pg_db.commit()
            self.pg_db.refresh(emp)
            return True, "Employee updated successfully", {"emp_id": emp.emp_id}
        except SQLAlchemyError as e:
            self.pg_db.rollback()
            return False, f"Error updating employee: {str(e)}", None

    def disable_employee(self, emp_id: int):
        try:
            emp = self.pg_db.query(Employee).filter(Employee.emp_id == emp_id).first()
            if not emp:
                return False, "Employee not found", None

            emp.status = 1
            self.pg_db.commit()
            self.pg_db.refresh(emp)
            return True, "Employee disabled successfully", {"emp_id": emp.emp_id}
        except SQLAlchemyError as e:
            self.pg_db.rollback()
            return False, f"Error disabling employee: {str(e)}", None

    def enable_employee(self, emp_id: int):
        try:
            emp = self.pg_db.query(Employee).filter(Employee.emp_id == emp_id).first()
            if not emp:
                return False, "Employee not found", None

            emp.status = 3
            self.pg_db.commit()
            self.pg_db.refresh(emp)
            return True, "Employee enabled successfully", {"emp_id": emp.emp_id}
        except SQLAlchemyError as e:
            self.pg_db.rollback()
            return False, f"Error enabling employee: {str(e)}", None
        
    def get_zones(self, login_id: int):
        try:
            if login_id ==1:
                zones = self.pg_db.query(Zones).all()
            else:
                zones = self.pg_db.query(Zones).filter(Zones.login_id == login_id).all()
            # create a dictionary to hold the zones data
            zones_data = {}
            for zone in zones:
                zones_data[zone.zone_id] = {
                    "office_name": zone.office_name,
                    "polygon": zone.polygon
                }
            return zones_data

        except SQLAlchemyError as e:
            return None

    def get_employees(self, dept_ids:list, login_id:int):
        try:
            query = self.pg_db.query(Employee, Department.dep_name).join(Department, Employee.dept_id == Department.dep_id)
            if 0 and 7 and 10 not in dept_ids:
                query = query.filter(Employee.dept_id.in_(dept_ids))
            if login_id != 1:
                query = query.filter(Employee.login_id == login_id)
            employees = query.all()
            emp_list = []
            for emp, dep_name in employees:
                emp_list.append({
                    "t_id": emp.id,
                    "emp_name": emp.emp_name,
                    "emp_contact": emp.emp_contact,
                    "emp_id": emp.emp_id,
                    "emp_station": emp.emp_station,
                    "dept_id": emp.dept_id,
                    "dept_name": dep_name,
                    "emp_cnic": emp.emp_cnic,
                    "login_id": emp.login_id,
                    "zone_id": emp.zone_id,
                    "status": emp.status
                })
            return {"employees": emp_list}
        except SQLAlchemyError as e:
            return False, f"Error retrieving employees: {str(e)}", None
        
    def get_stations(self, login_id: int):
        try:
            if login_id == 1:
                distinct_stations = self.pg_db.query(Employee.emp_station).distinct().all()
            else:
                distinct_stations = self.pg_db.query(Employee.emp_station).filter(Employee.login_id == login_id).distinct().all()
        #     create a valid dictionary
            station_list = [station[0] for station in distinct_stations if station[0] is not None]

            return {"stations": station_list}
        except SQLAlchemyError as e:
            return None
        
    def view_by_id(self, emp_id: int):
        try:
            emp, dep_name, company_name = self.pg_db.query(Employee, Department.dep_name, CorporateLogin.company_name).join(Department, Employee.dept_id == Department.dep_id).join(CorporateLogin, Employee.login_id == CorporateLogin.id).filter(Employee.emp_id == emp_id).first()
            if emp:
                emp_data = {
                    "t_id": emp.id,
                    "emp_name": emp.emp_name,
                    "emp_contact": emp.emp_contact,
                    "emp_id": emp.emp_id,
                    "emp_station": emp.emp_station,
                    "dept_id": emp.dept_id,
                    "dept_name": dep_name,
                    "company_name": company_name,
                    "emp_cnic": emp.emp_cnic,
                    "login_id": emp.login_id,
                    "zone_id": emp.zone_id,
                    "status": emp.status
                }
                return True, emp_data
            else:
                return False, None
        except SQLAlchemyError as e:
            return False, f"Error retrieving employee: {str(e)}", None
        
    def add_zone(self, officename: str, polygon: list, loginid: int):
        from app.models.shift_time import Zones
        from sqlalchemy.exc import SQLAlchemyError
        import json
        try:
            # check if polygon is an empty list
            if not polygon:
                return False, "Polygon cannot be empty", {}
            # Convert polygon list to string for storage
            polygon_str = json.dumps(polygon)
            zone = Zones(
                office_name=officename,
                polygon=polygon_str,
                login_id=loginid
            )
            self.pg_db.add(zone)
            self.pg_db.commit()
            self.pg_db.refresh(zone)
            return True, "Zone added successfully", {"zone_id": zone.zone_id}
        except SQLAlchemyError as e:
            self.pg_db.rollback()
            return False, f"Error adding zone: {str(e)}", {}