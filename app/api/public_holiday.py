from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.sqlserver import get_mssql_db
from app.db.postgres import get_pg_db
from app.schemas.public_holiday import AddHolidayRequest,UpdateHolidayRequest,DeleteHolidayRequest, PHResponse
from app.services.public_holiday_service import PublicHolidayService

router = APIRouter(prefix="/holiday", tags=["Public Holiday"])

@router.post("/add", response_model=PHResponse)
def add(
    payload: AddHolidayRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):

    service = PublicHolidayService(mssql_db, pg_db)
    success, message = service.add_holiday(
        payload.name,
        payload.date    
    )


    return PHResponse(success=success, message=message)

@router.post("/update", response_model=PHResponse)
def update(
    payload: UpdateHolidayRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):

    service = PublicHolidayService(mssql_db, pg_db)
    success, message = service.update_holiday(
        payload.id,
        payload.name,
        payload.date    
    )


    return PHResponse(success=success, message=message)

@router.post('/delete', response_model=PHResponse)
def delete(
    payload: DeleteHolidayRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = PublicHolidayService(mssql_db, pg_db)
    success, message = service.delete_holiday(payload.id)
    return PHResponse(success=success, message=message)

@router.post('/view', response_model=PHResponse)
def view(
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = PublicHolidayService(mssql_db, pg_db)
    success, message, data = service.view_holidays()
    return PHResponse(success=success, message=message, data=data)

