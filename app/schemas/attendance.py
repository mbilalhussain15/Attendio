from pydantic_settings import BaseSettings
from datetime import date 
from pydantic import field_validator
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel



class AttendanceRequest(BaseSettings):
    u_id: int
    emp_id: int
    x: float
    y: float

    @field_validator("u_id", mode="before")
    @classmethod
    def empty_string_to_none(cls, v):
        if v == "":
            return 0
        return v

class AttendanceRequestAcc(BaseSettings):
    u_id: int
    emp_id: int
    x: float
    y: float
    accuracy: float
    @field_validator("u_id", mode="before")
    @classmethod
    def empty_string_to_none(cls, v):
        if v == "":
            return 0
        return v

class AttendanceResponse(BaseSettings):
    success: bool
    message: str
    status: str = ''

class AttendanceResponseStatus(BaseSettings):
    success: bool
    message: str

class CheckedInRequest(BaseSettings):
    emp_id: int

class ReportRequest(BaseSettings):
    emp_id: int
    start_date: date
    end_date: date

class MeetingReportRequest(BaseSettings):
    emp_id: int
    att_id: int

class ShiftTime(BaseSettings):
    emp_id: List[int]
    shift_start: str
    shift_end: str
    assigned_shift: Optional[str] = None
    day_of_week: List[int]
    is_off: Optional[bool] = False
    updated_by: int
    filter: int
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None
    

class AttendanceStatus(BaseSettings):
    check_in: bool
    check_in_time: str
    check_out: bool
    check_out_time: str
    working_hour: str
    total_working_hour  : str = "8h 0m"
    is_off:bool
    ot_start: str
    ot_end: str
    ot_hours: str
    blacklisted: bool

class MeetingRequest(BaseSettings):
    emp_id: int
    meeting_location: str
    x: Decimal  # latitude
    y: Decimal  # longitude

class MeetingRequestAcc(BaseSettings):
    emp_id: int
    meeting_location: str
    x: Decimal  # latitude
    y: Decimal  # longitude
    accuracy: float

class EditAttendanceRequest(BaseSettings):
    att_id: int   
    emp_id: int
    status: str
    check_in: Optional[str] = None
    check_out: Optional[str] = None
class SummaryRequest(BaseModel):
    dept_ids: List[int]
    login_id: int
    month: Optional[str] = None

class TestResponse(BaseSettings):
    fcm_token: str
    device_type_id: int
    title: str

class AttendanceDeductionReason(BaseSettings):
    attendance_id: int

class HrAttendance(BaseSettings):
    emp_id: int
    date: date
    status: str
    check_in: Optional[str] = None
    check_out: Optional[str] = None

