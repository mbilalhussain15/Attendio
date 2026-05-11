from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.repositories.announcement_repo import AnnouncementRepository
from app.repositories.user_repo import UserRepository
from app.repositories.notification_repo import NotificationRepository
from app.utils.functions import notifications,format_timedelta

class AnnouncementService:
    def __init__(self, mssql_db: Session, pg_db: Session):
        self.announcement_repo = AnnouncementRepository(mssql_db, pg_db)
        self.user_repo = UserRepository(mssql_db, pg_db)
        self.noti_repo = NotificationRepository(mssql_db, pg_db)

    def add(self, subject:str, message:str,emp_ids:list, login_id:int):
        try:
            announcement = self.announcement_repo.add(subject,message,emp_ids,login_id)

            return True, "Announcement updated successfully"
        except Exception as e:
            print(f"Error updating Announcements: {e}")
            return False, "Failed to update Announcements"
        
    def view_announcements(self, login_id:int):
        try:
            announcements = self.announcement_repo.view_announcements(login_id)
            return True, "Announcements retrieved successfully", announcements
        except Exception as e:
            print(f"Error retrieving Announcements: {e}")
            return False, "Failed to retrieve Announcements", {}   

    def view_announcements_by_emp_id(self, emp_id:int):
        try:
            announcements = self.announcement_repo.view_announcements_by_emp_id(emp_id)
            return True, "Announcements retrieved successfully", announcements
        except Exception as e:
            print(f"Error retrieving Announcements: {e}")
            return False, "Failed to retrieve Announcements", {}
           
    def send_announcement(self, id:int):
        try:
            announcement = self.announcement_repo.get_announcement_by_id(id)
            
            if announcement:
                if announcement.get("sent_date"):
                    sent_date = announcement.get("sent_date")
                    time_diff = datetime.now() - sent_date
                    formatted_time_diff = format_timedelta(time_diff)
                    return False, f"Announcement already sent {formatted_time_diff} ago."
                
                emp_ids = announcement.get("emp_ids", [])
                for emp_id in emp_ids:
                    # if fcm token null continue
 
                    print(emp_id)
                    emp_login = self.user_repo.get_active_user(emp_id)
                    if not emp_login or not emp_login.fcm_token:  # Guard against None emp_login
                        print(f"Employee ID {emp_id} does not have an FCM token or is inactive. Skipping.")
                        continue
                    title = announcement.get("subject")
                    message = announcement.get("message")
                    response = notifications(token=emp_login.fcm_token, title=title, body=message, devices_type = emp_login.device_type_id)
                    if response[0] == 200:
                        print("Notification sent successfully. "+str(response[1]))
                        self.noti_repo.insert_notification(emp_id,title,"Announcemetn sent  "+ str(datetime.now()),response[0])
                    else:
                        self.noti_repo.insert_notification(emp_id,title,"Announcemetn not sent "+ str(datetime.now()),response[0])
                self.announcement_repo.mark_as_sent(id)     
                return True, "Notification sent successfully."+str(response[1])
        except Exception as e:
            print(f"Error sending notification: {e}")
            return False,"Notification not sent. "+str(e)

    def delete_announcement(self, id:int):
        try:
            deleted = self.announcement_repo.delete_announcement(id)
            if deleted:
                return True, "Announcement deleted successfully", {}
            return False, "Announcement not found", {}
        except Exception as e:
            print(f"Error deleting Announcements: {e}")
            return False, "Failed to delete Announcements", {}
        
    def edit_announcement(self, id:int, subject:str, message:str, emp_ids:list):
        try:
            announcement = self.announcement_repo.update_announcement(id, subject, message, emp_ids)
            if announcement:
                return True, "Announcement updated successfully", {}
            return False, "Announcement not found", {}
        except Exception as e:
            print(f"Error updating Announcements: {e}")
            return False, "Failed to update Announcements", {}