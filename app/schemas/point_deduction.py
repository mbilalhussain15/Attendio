from pydantic_settings import BaseSettings
from pydantic import field_validator
from typing import List, Optional


class PointDeductionRequest(BaseSettings):
    emp_id: int
    late_hours: int
    max_working_hours: int
    point_deduction_percent: int

class PolicyRequest(BaseSettings):
    emp_id: int
    
class PointDeductionResponse(BaseSettings):
    success: bool
    message: str
    data: Optional[dict] = None
