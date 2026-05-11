from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import field_validator

class CorpLogInRequest(BaseSettings):
    username: str
    password: str
    
class LoginRequest(BaseSettings):
    username: str
    contact: str
    device_id: str


class LoginResponse(BaseSettings):
    success: bool
    message: str
    data:  Optional[dict] = None


class ActiveStatusRequest(BaseSettings):
    u_id: int
    emp_id: int
    app_version: Optional[str] = None

    @field_validator("u_id", mode="before")
    @classmethod
    def empty_string_to_none(cls, v):
        if v == "":
            return 0
        return v


class ActiveStatusResponse(BaseSettings):
    success: bool
    message: str

class ActiveUsersRequest(BaseSettings):
    dept_ids: List[int]
    login_id: int