from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.sqlserver import get_mssql_db
from app.db.postgres import get_pg_db
from app.schemas.Employee import AddZoneRequest, EmployeeAddRequest, EmployeeResponse, zone_request, EmployeeRequest, EmployeeIdRequest
from app.services.employee_service import EmployeeService

router = APIRouter(prefix="/employee", tags=["Employee"])

@router.post("/view", response_model=EmployeeResponse)
def view(
    payload: EmployeeRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):

    service = EmployeeService(mssql_db, pg_db)
    success, message, data = service.view(
        payload.login_id,
        payload.dept_ids
    )


    return EmployeeResponse(success=success, message=message, data=data)

@router.post("/crud", response_model=EmployeeResponse)
def crud(
    payload: EmployeeAddRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):

    service = EmployeeService(mssql_db, pg_db)
    success, message, data = service.crud(
        payload.filter,
        payload.data
    )


    return EmployeeResponse(success=success, message=message, data=data)

@router.post("/zones", response_model=EmployeeResponse)
def zones(
    payload: zone_request,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)

):
    service = EmployeeService(mssql_db, pg_db)
    success, message, data = service.get_zones(
        payload.login_id
    )


    return EmployeeResponse(success=success, message=message, data=data)
    
@router.post("/stations", response_model=EmployeeResponse)
def stations(
    payload: zone_request,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)

):
    service = EmployeeService(mssql_db, pg_db)
    success, message, data = service.get_stations(payload.login_id)


    return EmployeeResponse(success=success, message=message, data=data)

@router.post("/view-by-id", response_model=EmployeeResponse)
def view_by_id(
    payload: EmployeeIdRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = EmployeeService(mssql_db, pg_db)
    success, message, data = service.view_by_id(payload.emp_id)

    return EmployeeResponse(success=success, message=message, data=data)


@router.post("/add-zone", response_model=EmployeeResponse)
def add_zone(
    payload: AddZoneRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = EmployeeService(mssql_db, pg_db)
    success, message, data = service.add_zone(
        payload.officename,
        payload.polygon,
        payload.login_id
    )
    return EmployeeResponse(success=success, message=message, data=data)