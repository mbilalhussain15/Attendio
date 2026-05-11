from pydantic_settings import BaseSettings
from pydantic import field_validator
from typing import List, Optional



class LeaveRequest(BaseSettings): 
    emp_id: int
    leave_type_id: int
    filter: str
    reason: str

class LeaveAllocationRequest(BaseSettings):
    emp_id: int
    year:int

class LeaveResponse(BaseSettings):
    success: bool
    message: str
    data: Optional[dict] = None

class UpdateStatusRequest(BaseSettings):
    leave_id: int
    emp_id: int
    new_status: int

class DeptLeavesRequest(BaseSettings):
    dept_ids: List[int]
    login_id: int