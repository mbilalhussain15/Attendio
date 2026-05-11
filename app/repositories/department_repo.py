from app.models.user import User, EmpLogin, Employee, Department
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError    


class DepartmentRepository:
    def __init__(self, mssql_db: Session, pg_db: Session):
        self.mssql_db = mssql_db
        self.pg_db = pg_db
    
    def departments(self, login_id: int):
        try:
            departments_result = self.pg_db.query(Department).all()
            if login_id != 1:
                departments_result = self.pg_db.query(Department).filter(Department.login_id == login_id).all()
             # make leaves a valid dictionary
            departments = {
                dept.dep_id: {k: v for k, v in dept.__dict__.items() if not k.startswith("_")}
                for dept in departments_result
            }
            return departments
        except SQLAlchemyError as e:
            print("Error Occurred:", e)
            return None
    
    def add_department(self, dep_name:str, login_id:int):
        try:
            existing_department = self.pg_db.query(Department).filter(Department.dep_name == dep_name, Department.login_id == login_id).first()
            if existing_department:
                return False, "Department with this name already exists", None
            
            new_department = Department(dep_name=dep_name, login_id=login_id)
            self.pg_db.add(new_department)
            self.pg_db.commit()
            return True, "Department added successfully", {"dep_id": new_department.dep_id, "dep_name": new_department.dep_name}
        except SQLAlchemyError as e:
            print("Error Occurred:", e)
            return False, "An error occurred while adding the department", None