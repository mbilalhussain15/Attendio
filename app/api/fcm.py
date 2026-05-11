from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.sqlserver import get_mssql_db
from app.db.postgres import get_pg_db
from app.schemas.fcm import FCMRequest, FCMResponse
from app.services.fcm_service import FCMService

router = APIRouter(prefix="/fcm", tags=["FCM"])

@router.post("/update-fcm", response_model=FCMResponse)
def update_fcm(
    payload: FCMRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):

    service = FCMService(mssql_db, pg_db)
    success, message , data= service.update_fcm(
        payload.u_id,
        payload.emp_id,
        payload.fcm_token,

    )


    return FCMResponse(success=success, message=message)