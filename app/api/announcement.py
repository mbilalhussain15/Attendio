from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.sqlserver import get_mssql_db
from app.db.postgres import get_pg_db
from app.schemas.announcement import AnnouncementEditRequest, AnnouncementRequest, AnnouncementResponse, AnnouncementSendRequest, AnnouncementViewRequest
from app.services.announcement_service import AnnouncementService



router = APIRouter(prefix="/announcement", tags=["ANNOUNCEMENT"])

@router.post("/add", response_model=AnnouncementResponse)
def add(
    payload: AnnouncementRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = AnnouncementService(mssql_db, pg_db)
    success, message = service.add(
        subject=payload.subject,
        message=payload.message,
        emp_ids=payload.emp_ids,
        login_id=payload.login_id
    )
    return {"success": success, "message": message}

@router.post('/view', response_model=AnnouncementResponse)
def view(
    payload: AnnouncementViewRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = AnnouncementService(mssql_db, pg_db)

    success, message, data = service.view_announcements(login_id=payload.login_id)
    return AnnouncementResponse(success=success, message=message, data=data)

@router.post('/send', response_model= AnnouncementResponse)
def send( 
    payload: AnnouncementSendRequest,   
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
    ):

    service = AnnouncementService(mssql_db, pg_db)
    success, message = service.send_announcement(
        id=payload.id
    )
    return AnnouncementResponse(success=success, message=message)

@router.post('/view-by-emp', response_model=AnnouncementResponse)
def view_by_emp(
    payload: AnnouncementSendRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = AnnouncementService(mssql_db, pg_db)
    success, message, data = service.view_announcements_by_emp_id(emp_id=payload.id)
    return AnnouncementResponse(success=success, message=message, data=data)

@router.post('/delete', response_model=AnnouncementResponse)
def delete_announcement(
    payload: AnnouncementSendRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = AnnouncementService(mssql_db, pg_db)
    success, message, data = service.delete_announcement(id=payload.id)
    return AnnouncementResponse(success=success, message=message, data=data)

@router.post('/edit', response_model=AnnouncementResponse)
def edit_announcement(
    payload: AnnouncementEditRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = AnnouncementService(mssql_db, pg_db)
    success, message, data = service.edit_announcement(
        id=payload.id,
        subject=payload.subject,
        message=payload.message,
        emp_ids=payload.emp_ids
    )
    return AnnouncementResponse(success=success, message=message, data=data)
