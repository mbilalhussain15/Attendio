from pydantic_settings import BaseSettings
from pydantic import field_validator
from typing import List, Optional

class OTPRequest(BaseSettings):
    u_id: Optional[int] = None
    device_id: str
    fcm_token: str
    device_type_id: int
    app_version: str = None
    os_version: str = None
    brand: str = None
    model: str = None
    is_active: bool = True
    otp: str = None
    emp_id: int

    @field_validator("u_id", mode="before")
    @classmethod
    def empty_string_to_none(cls, v):
        if v == "":
            return 0
        return v

class OTPResponse(BaseSettings):
    success: bool
    message: str
