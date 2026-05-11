from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.sqlserver import get_mssql_db
from app.db.postgres import get_pg_db
from app.schemas.zone import AddZoneRequest, zone_request, ZoneResponse, EditZoneRequest, DeleteZoneRequest
from app.services.zone_service import ZoneService

router = APIRouter(prefix="/zone", tags=["Zone"])


@router.post("/add-zone", response_model=ZoneResponse)
def add_zone(
    payload: AddZoneRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = ZoneService(mssql_db, pg_db)
    success, message, data = service.add_zone(
        payload.officename,
        payload.polygon,
        payload.login_id
    )
    return ZoneResponse(success=success, message=message, data=data)


@router.post("/view-zones", response_model=ZoneResponse)
def zones(
    payload: zone_request,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)

):
    service = ZoneService(mssql_db, pg_db)
    success, message, data = service.get_zones(
        payload.login_id
    )


    return ZoneResponse(success=success, message=message, data=data)

@router.post("/edit-zone", response_model=ZoneResponse)
def edit_zone(
    payload: EditZoneRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = ZoneService(mssql_db, pg_db)
    success, message, data = service.edit_zone(
        payload.zone_id,
        payload.officename,
        payload.polygon,
        payload.login_id
    )
    return ZoneResponse(success=success, message=message, data=data)

@router.post("/delete-zone", response_model=ZoneResponse)
def delete_zone(
    payload: DeleteZoneRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = ZoneService(mssql_db, pg_db)
    success, message, data = service.delete_zone(
        payload.zone_id
    )
    return ZoneResponse(success=success, message=message, data=data)