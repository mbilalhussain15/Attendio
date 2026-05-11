from pydantic_settings import BaseSettings
from pydantic import field_validator



class UpdateCoordinatesRequest(BaseSettings):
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


class UpdateCoordinatesResponse(BaseSettings):
    success: bool
    message: str
