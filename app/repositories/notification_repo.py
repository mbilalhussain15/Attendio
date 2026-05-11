
from app.models.notification import Notification
from sqlalchemy import text, func
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime, date
from decimal import Decimal

class NotificationRepository:

    def __init__(self, mssql_db, pg_db):
        self.mssql_db = mssql_db
        self.pg_db = pg_db

    def get_notification(self, emp_id):
        return (
            self.mssql_db.query(Notification)
            .filter(Notification.emp_id == emp_id)
            .first()
        )

    def insert_notification(self, emp_id: int, title: str, body: str, response:str):
        try:
            notification = Notification(
                emp_id=emp_id,
                sent_date=datetime.now(),
                title=title,
                body=body,
                response=response, 
            )

            self.pg_db.add(notification)
            self.pg_db.commit()
            self.pg_db.refresh(notification)

            return notification

        except SQLAlchemyError as e:
            self.pg_db.rollback()
            raise e

    def last_sent_notifcation(self, emp_id: int, stage: int, check:str):
          if check == "check_in":
            body = f"Your shift started {stage} minutes ago. Please reach your office location."
            return (
                self.pg_db.query(Notification)
                .filter(
                    Notification.emp_id == emp_id,
                    Notification.body == body,
                    func.date(Notification.sent_date) == date.today()
                )
                .first()
                is not None
            )
          else:
            return (
                self.pg_db.query(Notification)
                .filter(
                    Notification.emp_id == emp_id,
                    Notification.title == 'Shift Ended',
                    func.date(Notification.sent_date) == date.today()
                )
                .first()
                is not None
            )          