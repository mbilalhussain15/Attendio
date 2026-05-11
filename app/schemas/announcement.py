from typing import List, Optional
from pydantic_settings import BaseSettings

class AnnouncementRequest(BaseSettings):
    subject: str 
    message: str
    emp_ids: List[int]
    login_id: int
    # emp_name: str
    # emp_contact: str
    # emp_code: int
    # dept_id: int
    # status: int
    # emp_cnic: Optional[str] = None
    # emp_station: str 

class AnnouncementViewRequest(BaseSettings):
    login_id: int
    
class AnnouncementEditRequest(BaseSettings):
    id: int
    subject: str 
    message: str
    emp_ids: List[int] 

class AnnouncementSendRequest(BaseSettings):
    id: int


class AnnouncementResponse(BaseSettings):
    success: bool
    message: str
    data: Optional[dict] = None
    