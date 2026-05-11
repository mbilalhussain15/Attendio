from pydantic_settings import BaseSettings
from datetime import date
from pydantic import field_validator
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel


class DepartmentRequest(BaseSettings):
    login_id: int

class AddDepartmentRequest(BaseSettings):
    dep_name: str
    login_id: int

class DepartmentResponse(BaseSettings):
    success: bool
    message: str
    data: Optional[dict] = None