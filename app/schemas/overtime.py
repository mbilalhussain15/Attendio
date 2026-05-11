from decimal import Decimal
from typing import List, Optional
from pydantic_settings import BaseSettings

class OvertimeRequest(BaseSettings):

    emp_id: int
    duration:int
    reason: str
    x: Decimal  # latitude
    y: Decimal  # longitude

class OvertimeRecord(BaseSettings):
    emp_id: int

class OvertimeResponse(BaseSettings):
    success: bool
    message: str
    data: Optional[dict] = None
    