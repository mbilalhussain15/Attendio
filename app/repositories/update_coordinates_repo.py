from datetime import datetime
from sqlalchemy.orm import Session
from app.models.user import User, EmpLogin

class CoordinatesRepository:
    def __init__(self, mssql_db: Session, pg_db: Session):
        self.mssql_db = mssql_db
        self.pg_db = pg_db

    def update(self, emp_id: int, x: float, y: float):
        emp = self.pg_db.query(EmpLogin).filter(EmpLogin.emp_id == emp_id).first()
        if emp:
            emp.x = x
            emp.y = y
            emp.last_reporting = datetime.now()
            self.pg_db.commit()