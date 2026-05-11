from urllib import response
from app.repositories.user_repo import UserRepository
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

class FCMService:

    def __init__(self,mssql_db: Session, pg_db: Session):
        self.user_repo = UserRepository(mssql_db, pg_db)

    def update_fcm(self, u_id: int, emp_id: int, fcm_token: str):
        try:
            self.user_repo.update_fcm_token(emp_id, fcm_token)
            return True, "FCM token updated successfully", None
        except Exception as e:
            print(f"Error updating FCM token: {e}")
            return False, "Failed to update FCM token", None