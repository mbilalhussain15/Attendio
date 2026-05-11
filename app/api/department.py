from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.sqlserver import get_mssql_db
from app.db.postgres import get_pg_db
from app.services.department_service import  DepartmentService
from app.schemas.departments import DepartmentResponse, DepartmentRequest, AddDepartmentRequest

router = APIRouter(prefix="/departments", tags=["DEPARTMENTS"])

@router.post("/view", response_model=DepartmentResponse)
def departments(
    payload:DepartmentRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = DepartmentService(mssql_db, pg_db)
    success, message, data = service.departments(login_id=payload.login_id)
    return DepartmentResponse(success=success, message=message, data=data)

@router.post("/add", response_model=DepartmentResponse)
def add_department(
    payload:AddDepartmentRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = DepartmentService(mssql_db, pg_db)
    success, message, data = service.add_department(dep_name=payload.dep_name, login_id=payload.login_id)
    return DepartmentResponse(success=success, message=message, data=data)

