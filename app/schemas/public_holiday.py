from pydantic_settings import BaseSettings
from pydantic import field_validator
from typing import List, Optional

class AddHolidayRequest(BaseSettings):
    name: str
    date: str

class UpdateHolidayRequest(BaseSettings):
    id: int
    name: str
    date: str

class DeleteHolidayRequest(BaseSettings):
    id: int
    
class PHResponse(BaseSettings):
    success: bool
    message: str
    data: Optional[dict] = None
