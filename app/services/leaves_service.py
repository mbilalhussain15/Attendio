from sqlalchemy.orm import Session
from datetime import date, datetime, timedelta
from app.repositories.leave_repo import LeaveRepository
from app.repositories.announcement_repo import AnnouncementRepository

from app.repositories.user_repo import UserRepository
from app.repositories.notification_repo import NotificationRepository
from app.utils.functions import notifications,format_timedelta


class LeaveService:
    def __init__(self, mssql_db: Session, pg_db: Session):
        self.leave_repo = LeaveRepository(mssql_db, pg_db)
        self.user_repo = UserRepository(mssql_db, pg_db)
        self.noti_repo = NotificationRepository(mssql_db, pg_db)

    def take_leaves(self, emp_id:int, leave_type_id:int ,filter:str , reason:str):
        try:
            
            if filter == "Today":
                start_date = date.today()
                end_date = date.today()
                total_days = 1
            elif filter == "Tomorrow":
                start_date = date.today() + timedelta(days=1)
                end_date = date.today() + timedelta(days=1)
                total_days = 1
            elif filter == "For Next 2 days":
                start_date = date.today() + timedelta(days=1)
                end_date = date.today() + timedelta(days=2)
                total_days = 2

            success, message = self.leave_repo.take_leaves(emp_id, leave_type_id, start_date, end_date, total_days, reason)
            if success:
                return True, message
            else:
                return False, message
        except Exception as e:
            print(f"Error updating Announcements: {e}")
            return False, "Error Occured while taking leaves"
        
    def view_leave_type(self):
        try:
            leave_types = self.leave_repo.view_leave_type()
            return True, "Leave types retrieved successfully", leave_types
        except Exception as e:
            print(f"Error retrieving Leave types: {e}")
            return False, "Failed to retrieve Leave types", {}   

    def view_allocated_leaves(self, emp_id:int, year:int):
        try:
            leaves = self.leave_repo.view_allocated_leaves(emp_id, year)
            # create dict
            if leaves:
                return True, "Allocated leaves retrieved successfully", leaves
            else:
                return True, "No allocated leaves found for the employee", {}
        except Exception as e:
            print(f"Error retrieving Allocated leaves: {e}")
            return False, "Failed to retrieve Allocated leaves", {}
        
    def update_leave_status(self, leave_id: int, new_status: int, emp_id: int):
        try:
            success, message = self.leave_repo.update_leave_status(leave_id, new_status)
            if success:

                emp_login = self.user_repo.get_active_user(emp_id)
                if new_status == 2:
                    response = notifications(token=emp_login.fcm_token, title="Leave Request Approved", body="Your leave request has been approved.", devices_type = emp_login.device_type_id)
                elif new_status == 3:
                    response = notifications(token=emp_login.fcm_token, title="Leave Request Rejected", body="Your leave request has been rejected.", devices_type = emp_login.device_type_id)
                
                if response[0] == 200:
                    print("Notification sent successfully.")
                else:
                    pass

                return True, message
            else:
                return False, message
        except Exception as e:
            print(f"Error updating leave status: {e}")
            return False, "Failed to update leave status"
        
    def view_dept_leaves(self, dept_ids: list, login_id:int):
        try:
            leaves = self.leave_repo.view_dept_leaves(dept_ids, login_id)
            if leaves:
                return True, "Department leaves retrieved successfully", leaves
            else:
                return True, "No leaves found for the department", {}
        except Exception as e:
            print(f"Error retrieving Department leaves: {e}")
            return False, "Failed to retrieve Department leaves", {}