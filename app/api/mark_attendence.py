from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.sqlserver import get_mssql_db
from app.db.postgres import get_pg_db
from app.schemas.attendance import HrAttendance, AttendanceRequest, TestResponse, AttendanceResponse, CheckedInRequest,AttendanceStatus, MeetingRequest, ShiftTime, EditAttendanceRequest, AttendanceRequestAcc, MeetingRequestAcc
from app.services.attendance_service import  AttendanceService
from fastapi import Request

router = APIRouter(prefix="/attendance", tags=["ATTENDANCE"])

@router.post("/mark-attendance", response_model=AttendanceResponse)
def mark_attendance(
    payload: AttendanceRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = AttendanceService(mssql_db, pg_db)
    success, message,status = service.mark_attendance(
        payload.u_id,
        payload.emp_id,
        payload.x,
        payload.y,
    )
    return AttendanceResponse(success=success, message=message,status=status)

@router.post("/mark-attendance-acc", response_model=AttendanceResponse)
def mark_attendance(
    payload: AttendanceRequestAcc,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = AttendanceService(mssql_db, pg_db)
    success, message = service.mark_attendance_acc(
        payload.u_id,
        payload.emp_id,
        payload.x,
        payload.y,
        payload.accuracy
    )
    return AttendanceResponse(success=success, message=message)

@router.post("/is-checked-in", response_model=AttendanceStatus)
def is_checked_in(
    payload: CheckedInRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = AttendanceService(mssql_db, pg_db)
    response = service.is_checked_in(
        payload.emp_id,
    )

    return AttendanceStatus(**response)

@router.post("/meetings", response_model=AttendanceResponse)
def create_meeting(payload: MeetingRequest, pg_db: Session = Depends(get_pg_db)):
    service = AttendanceService(None, pg_db)  # assuming no mssql needed
    success, message,status = service.insert_meeting(
        emp_id=payload.emp_id,
        meeting_location=payload.meeting_location,
        latitude=str(payload.x),
        longitude=str(payload.y)
    )
    return AttendanceResponse(success=success, message=message,status=status)

@router.post("/meetings-acc", response_model=AttendanceResponse)
def create_meeting(payload: MeetingRequestAcc, pg_db: Session = Depends(get_pg_db)):
    service = AttendanceService(None, pg_db)  # assuming no mssql needed
    success, message = service.insert_meeting_acc(
        emp_id=payload.emp_id,
        meeting_location=payload.meeting_location,
        latitude=str(payload.x),
        longitude=str(payload.y),
        accuracy=payload.accuracy
    )
    return AttendanceResponse(success=success, message=message)

@router.post("/update-shift",response_model=AttendanceResponse)
def update_shift(
    payload: ShiftTime,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = AttendanceService(mssql_db, pg_db)
    success, message = service.update_shift(
        payload.emp_id,
        payload.shift_start,
        payload.shift_end,
        payload.day_of_week,
        payload.filter,
        payload.updated_by,
        payload.effective_from,
        payload.effective_to,
        payload.assigned_shift,
        payload.is_off
    )

    return AttendanceResponse(success=success, message=message)


@router.post("/edit-attendance", response_model=AttendanceResponse)
def edit_attendance(
    payload:EditAttendanceRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = AttendanceService(mssql_db, pg_db)
    success, message = service.edit_attendance(
        payload.att_id,
        payload.emp_id,
        payload.status,
        payload.check_in,
        payload.check_out
    )

    return AttendanceResponse(success=success, message=message)

@router.post("/test-noti", response_model=AttendanceResponse)
def login(
    payload: TestResponse,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):

    service = AttendanceService(mssql_db, pg_db)
    success, message = service.test_noti(
        payload.fcm_token,
        payload.title,
        payload.device_type_id
    )


    return AttendanceResponse(success=success, message=message)

@router.post("/blacklist", response_model = AttendanceResponse)
def blacklist(payload: CheckedInRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)):

    service = AttendanceService(mssql_db, pg_db)
    success, message = service.blacklist(
    payload.emp_id
    )


    return AttendanceResponse(success=success, message=message)

@router.post("/get-shift-records")
def get_shift_records(payload: CheckedInRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)):

    service = AttendanceService(mssql_db, pg_db)
    success, message, data = service.get_shift_records(
    payload.emp_id
    )


    return {"success": success, "message": message, "data": data}

@router.post("/hr-mark-attendance", response_model = AttendanceResponse)
def hr_mark_att(payload: HrAttendance,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)):

    service = AttendanceService(mssql_db, pg_db)
    success, message = service.hr_mark_att(
    payload.emp_id, 
    payload.date, 
    payload.status, 
    payload.check_in, 
    payload.check_out
    )


    return AttendanceResponse(success=success, message=message)

# @router.post("/accuracy", response_model=AttendanceResponse)
# def login(
#     payload: TestResponse,
#     mssql_db: Session = Depends(get_mssql_db),
#     pg_db: Session = Depends(get_pg_db)
# ):

#     service = AttendanceService(mssql_db, pg_db)
#     success, message = service.test_noti(
#         payload.fcm_token,
#         payload.title,
#         payload.device_type_id
#     )


#     return AttendanceResponse(success=success, message=message)

