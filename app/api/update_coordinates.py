from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.sqlserver import get_mssql_db
from app.db.postgres import get_pg_db
from app.schemas.update_coordinates import UpdateCoordinatesRequest, UpdateCoordinatesResponse
from app.services.coordinates_service import CoordinatesService

router = APIRouter(prefix="/coordinates", tags=["coordinates"])

@router.post("/update", response_model=UpdateCoordinatesResponse)
def update_coordinates(
    payload: UpdateCoordinatesRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = CoordinatesService(mssql_db, pg_db)
    success, message = service.update_coordinates(
        payload.u_id,
        payload.emp_id,
        payload.x,
        payload.y,
    )

    return UpdateCoordinatesResponse(success=success, message=message)