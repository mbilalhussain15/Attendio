from pydantic_settings import BaseSettings
from pydantic import field_validator



class FCMRequest(BaseSettings):
    u_id: int
    emp_id: int
    fcm_token: str

    @field_validator("u_id", mode="before")
    @classmethod
    def empty_string_to_none(cls, v):
        if v == "":
            return 0
        return v


class FCMResponse(BaseSettings):
    success: bool
    message: str