from typing import List, Optional
from pydantic_settings import BaseSettings

class EmployeeAddRequest(BaseSettings):
    filter: str 
    data: List
    # emp_name: str
    # emp_contact: str
    # emp_code: int
    # dept_id: int
    # status: int
    # emp_cnic: Optional[str] = None
    # emp_station: str 

class EmployeeRequest(BaseSettings):
    login_id: int
    dept_ids: List[int]


class zone_request(BaseSettings):
    login_id: int
    
class EmployeeResponse(BaseSettings):
    success: bool
    message: str
    data: Optional[dict] = None

class EmployeeIdRequest(BaseSettings):
    emp_id: int

class AddZoneRequest(BaseSettings):
    officename: str
    polygon: List[List[float]]
    login_id: int

    
