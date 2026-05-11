
from app.models.user import EmpLogin
from app.models.announcement import hr_announcement, hr_announcement_emp

from sqlalchemy import text, func
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime, date
from decimal import Decimal


class AnnouncementRepository:
    def __init__(self, mssql_db, pg_db):
        self.mssql_db = mssql_db
        self.pg_db = pg_db

    def add(self, subject:str, message:str, emp_ids:list, login_id:int):
        try:
            announcement = hr_announcement(
                subject=subject,
                message=message,
                created_date=datetime.now(),
                login_id=login_id
            )
            self.pg_db.add(announcement)
            self.pg_db.commit()
            self.pg_db.refresh(announcement)

            for emp_id in emp_ids:
                announcement_emp = hr_announcement_emp(
                    announcement_id=announcement.id,
                    emp_id=emp_id
                )
                self.pg_db.add(announcement_emp)

            self.pg_db.commit()

            return announcement

        except SQLAlchemyError as e:
            self.pg_db.rollback()
            raise e
        
    def view_announcements(self, login_id:int):
        try:
            announcements = self.pg_db.query(hr_announcement).filter(hr_announcement.login_id == login_id).all()
            result = {}
            for ann in announcements:
                emp_ids = self.pg_db.query(hr_announcement_emp.emp_id).filter(hr_announcement_emp.announcement_id == ann.id).all()
                emp_ids = [emp_id[0] for emp_id in emp_ids]
                result[ann.id] = {
                    "id": ann.id,
                    "subject": ann.subject,
                    "message": ann.message,
                    "created_date": ann.created_date,
                    "emp_ids": emp_ids
                }
            return result
        except SQLAlchemyError as e:
            raise e

    def get_announcement_by_id(self,id:int):
        try:
            announcement = self.pg_db.query(hr_announcement).filter(hr_announcement.id == id).first()
            if announcement:
                emp_ids = self.pg_db.query(hr_announcement_emp.emp_id).filter(hr_announcement_emp.announcement_id == announcement.id).all()
                emp_ids = [emp_id[0] for emp_id in emp_ids]
                return {
                    "id": announcement.id,
                    "subject": announcement.subject,
                    "message": announcement.message,
                    "created_date": announcement.created_date,
                    "sent_date": announcement.sent_date,
                    "emp_ids": emp_ids
                }
            return None
        except SQLAlchemyError as e:
            raise e

    def delete_announcement(self, id:int):
        try:
            announcement = self.pg_db.query(hr_announcement).filter(hr_announcement.id == id).first()
            if announcement:
                self.pg_db.delete(announcement)
                self.pg_db.commit()
                return True
            return False
        except SQLAlchemyError as e:
            self.pg_db.rollback()
            raise e
    
    def update_announcement(self, id:int, subject:str, message:str, emp_ids:list):
        try:
            announcement = self.pg_db.query(hr_announcement).filter(hr_announcement.id == id).first()
            if announcement:
                announcement.subject = subject
                announcement.message = message
                self.pg_db.commit()

                # Update employee associations
                self.pg_db.query(hr_announcement_emp).filter(hr_announcement_emp.announcement_id == id).delete()
                for emp_id in emp_ids:
                    announcement_emp = hr_announcement_emp(
                        announcement_id=id,
                        emp_id=emp_id
                    )
                    self.pg_db.add(announcement_emp)
                self.pg_db.commit()

                return True
            return False
        except SQLAlchemyError as e:
            self.pg_db.rollback()
            raise e

    def view_announcements_by_emp_id(self, emp_id: int):
        try:
            announcements = (
                self.pg_db.query(hr_announcement)
                .join(
                    hr_announcement_emp,
                    hr_announcement.id == hr_announcement_emp.announcement_id
                )
                .filter(hr_announcement_emp.emp_id == emp_id)
                .filter(hr_announcement.sent_date.isnot(None))
                .order_by(hr_announcement.created_date.desc())
                .all()  # Get ALL matching announcements, not just first
            )

            result = {
                ann.id: {
                    "id": ann.id,
                    "subject": ann.subject,
                    "message": ann.message,
                    "sent_date": ann.sent_date
                }
                for ann in announcements
            }

            return result

        except SQLAlchemyError as e:
            raise e


    def mark_as_sent(self, id:int):
        try:
            announcement = self.pg_db.query(hr_announcement).filter(hr_announcement.id == id).first()
            if announcement:
                announcement.sent_date = datetime.now()
                self.pg_db.commit()
                return True
            return False
        except SQLAlchemyError as e:
            self.pg_db.rollback()
            raise e
        
    def delete_announcement(self, id:int):
        try:
            announcement = self.pg_db.query(hr_announcement).filter(hr_announcement.id == id).first()
            if announcement:
                self.pg_db.delete(announcement)
                self.pg_db.commit()
                return True
            return False
        except SQLAlchemyError as e:
            self.pg_db.rollback()
            raise e
        

