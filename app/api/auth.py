from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.sqlserver import get_mssql_db
from app.db.postgres import get_pg_db
from app.schemas.auth import ActiveUsersRequest, LoginRequest, LoginResponse, ActiveStatusRequest, ActiveStatusResponse, CorpLogInRequest
from app.schemas.otp import OTPRequest, OTPResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/corp-login", response_model=LoginResponse)
def login(
    payload: CorpLogInRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):

    service = AuthService(mssql_db, pg_db)
    success, message , data= service.corp_login(
        payload.username,
        payload.password,

    )


    return LoginResponse(success=success, message=message, data=data)

@router.post("/login", response_model=LoginResponse)
def login(
    payload: LoginRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):

    service = AuthService(mssql_db, pg_db)
    success, message , data= service.login(
        payload.username,
        payload.contact,
        payload.device_id,
    )


    return LoginResponse(success=success, message=message, data=data)

@router.post("/verify-otp", response_model=OTPResponse)
def verify_otp(
    payload: OTPRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = AuthService(mssql_db, pg_db)
    success, message = service.verify_otp(
        payload.u_id,
        payload.device_id,
        payload.otp,
        payload.fcm_token,
        payload.app_version,
        payload.os_version,
        payload.brand,
        payload.model,
        payload.emp_id,
        payload.device_type_id
    )

    return OTPResponse(success=success, message=message)

@router.post("/is-active", response_model=ActiveStatusResponse)
def is_active(
    payload: ActiveStatusRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = AuthService(mssql_db, pg_db)
    success, message = service.is_active(
        payload.u_id,
        payload.emp_id,
        payload.app_version
    )

    return ActiveStatusResponse(success=success, message=message)

@router.post("/logout", response_model=ActiveStatusResponse)
def logout(
    payload: ActiveStatusRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = AuthService(mssql_db, pg_db)
    success, message = service.logout(
        payload.u_id,
        payload.emp_id
    )

    return ActiveStatusResponse(success=success, message=message)

@router.post("/active-users")
def get_active_users(
    payload: ActiveUsersRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = AuthService(mssql_db, pg_db)
    active_users = service.get_all_active_users(payload.dept_ids, payload.login_id)

    return LoginResponse(success=active_users[0], message=active_users[1], data=active_users[2])

