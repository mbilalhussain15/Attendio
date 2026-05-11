from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.sqlserver import get_mssql_db
from app.db.postgres import get_pg_db
from app.schemas.overtime import OvertimeRequest, OvertimeResponse, OvertimeRecord
from app.services.announcement_service import AnnouncementService
from app.services.overtime_service import OvertimeService



router = APIRouter(prefix="/overtime", tags=["OVERTIME"])

@router.post("/add", response_model=OvertimeResponse)
def add(
    payload: OvertimeRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = OvertimeService(mssql_db, pg_db)
    success, message = service.add(
        emp_id=payload.emp_id,
        duration=payload.duration,
        reason=payload.reason,
        x=payload.x,
        y=payload.y
    )
    return {"success": success, "message": message}

@router.post("/view")
def view(
    payload: OvertimeRecord,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = OvertimeService(mssql_db, pg_db)
    success, message, data = service.view(payload.emp_id)
    return {"success": success, "message": message, "data": data}