from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.sqlserver import get_mssql_db
from app.db.postgres import get_pg_db
from app.schemas.attendance import ReportRequest, MeetingReportRequest, CheckedInRequest, SummaryRequest,AttendanceDeductionReason
from app.services.attendance_service import  AttendanceService

router = APIRouter(prefix="/attendance", tags=["ATTENDANCE"])

@router.post("/attendence-report")
def report(
    payload: ReportRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = AttendanceService(mssql_db, pg_db)
    success, message, data = service.report(
        emp_id=payload.emp_id,
        start_date=payload.start_date,
        end_date=payload.end_date
    )
    return {"success": success, "message": message, "data": data}


@router.post("/meeting-report")
def report(
    payload: MeetingReportRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = AttendanceService(mssql_db, pg_db)
    success, message, data = service.meeting_report(
        emp_id=payload.emp_id,
        att_id=payload.att_id,
    )
    return {"success": success, "message": message, "data": data}


@router.post("/month-count")
def month_count(
    payload: CheckedInRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = AttendanceService(mssql_db, pg_db)
    success, message, data = service.month_count(
        emp_id=payload.emp_id
    )
    return {"success": success, "message": message, "data": data}

@router.post("/monthly-summary")
def monthly_summary(
    payload: SummaryRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = AttendanceService(mssql_db, pg_db)
    success, message, data= service.monthly_summary(
        dept_ids = payload.dept_ids,
        login_id = payload.login_id,
        month = payload.month
    )
    return {"success": success, "message": message, "data":data}

@router.post("/daily-summary")
def daily_summary(
    payload: SummaryRequest,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = AttendanceService(mssql_db, pg_db)
    success, message, data= service.daily_summary(
        dept_ids = payload.dept_ids,
        login_id = payload.login_id
    )
    return {"success": success, "message": message, "data":data}


@router.post("/attendance-deduction-reason")
def attendance_deduction_reason(
    payload: AttendanceDeductionReason,
    mssql_db: Session = Depends(get_mssql_db),
    pg_db: Session = Depends(get_pg_db)
):
    service = AttendanceService(mssql_db, pg_db)
    success, message = service.AttendanceDeductionReason(
        attendance_id = payload.attendance_id
    )
    return {"success": success, "message": message }
