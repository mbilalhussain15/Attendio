from typing import List, Optional
from pydantic_settings import BaseSettings

class zone_request(BaseSettings):
    login_id: int

class AddZoneRequest(BaseSettings):
    officename: str
    polygon: List[List[float]]
    login_id: int

class EditZoneRequest(BaseSettings):
    zone_id: int
    officename: str
    polygon: List[List[float]]
    login_id: int

class DeleteZoneRequest(BaseSettings):
    zone_id: int
    
class ZoneResponse(BaseSettings):
    success: bool
    message: str
    data: Optional[dict] = None