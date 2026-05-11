from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.sqlserver import get_mssql_db
from app.db.postgres import get_pg_db
from app.schemas.leaves import LeaveRequest, LeaveResponse, LeaveAllocationRequest, UpdateStatusRequest, DeptLeavesRequest
from app.services.leaves_service import LeaveService 



router = APIRouter(prefix="/leaves", tags=["LEAVES"])

@router.post("/take-leave", response_model=LeaveResponse)
def take_leave(
    payload: LeaveRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = LeaveService(mssql_db, pg_db)
    success, message = service.take_leaves(
        emp_id=payload.emp_id,
        leave_type_id=payload.leave_type_id,
        filter=payload.filter,
        reason=payload.reason
    )
    return {"success": success, "message": message}


@router.post('/view-leave-types', response_model=LeaveResponse)
def view(
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = LeaveService(mssql_db, pg_db)

    success, message, data = service.view_leave_type()
    return LeaveResponse(success=success, message=message, data=data)


@router.post('/view-allocated-leaves-by-emp', response_model=LeaveResponse)
def view_by_emp(
    payload: LeaveAllocationRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = LeaveService(mssql_db, pg_db)
    success, message, data = service.view_allocated_leaves(
        emp_id = payload.emp_id,
        year = payload.year)
    return LeaveResponse(success=success, message=message, data=data)

@router.post('/update-status', response_model=LeaveResponse)
def update_status(
    payload: UpdateStatusRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = LeaveService(mssql_db, pg_db)
    success, message = service.update_leave_status(payload.leave_id, payload.new_status, payload.emp_id)
    return LeaveResponse(success=success, message=message)

@router.post('/view-dept-leaves', response_model=LeaveResponse)
def view_dept_leaves(
    payload: DeptLeavesRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = LeaveService(mssql_db, pg_db)
    success, message, data = service.view_dept_leaves(payload.dept_ids, payload.login_id)
    return LeaveResponse(success=success, message=message, data={"leaves": data})