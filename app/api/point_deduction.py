from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.sqlserver import get_mssql_db
from app.db.postgres import get_pg_db
from app.schemas.point_deduction import PointDeductionRequest, PointDeductionResponse, PolicyRequest
from app.services.point_deduction_service import PointDeductionService



router = APIRouter(prefix="/points", tags=["POINT_DEDUCTION"])



@router.post("/update", response_model=PointDeductionResponse)
def update(
    payload: PointDeductionRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = PointDeductionService(mssql_db, pg_db)
    success, message = service.update_point_deduction(
        emp_id=payload.emp_id,
        late_hours=payload.late_hours,
        max_working_hours=payload.max_working_hours,
        point_deduction_percent=payload.point_deduction_percent
    )
    return {"success": success, "message": message}

@router.post('/view', response_model=PointDeductionResponse)
def view(
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = PointDeductionService(mssql_db, pg_db)

    success, message, data = service.view_point_deductions()
    return PointDeductionResponse(success=success, message=message, data=data)

@router.post('/policy')
def view_policy(
    payload: PolicyRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = PointDeductionService(mssql_db, pg_db)

    success, message, data = service.view_point_deduction_policy(emp_id=payload.emp_id)
    return {"success":success, "message":message, "data":data}




