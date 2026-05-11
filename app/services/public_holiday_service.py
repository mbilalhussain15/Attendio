from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.repositories.public_holiday_repo import PublicHolidayRepository


class PublicHolidayService:
    def __init__(self, mssql_db: Session, pg_db: Session):
        self.public_holiday_repo = PublicHolidayRepository(mssql_db, pg_db)

    def add_holiday(self, name: str, date: str):
        try:
            self.public_holiday_repo.add(name, date)
            return True, "Public holiday added successfully"
        except Exception as e:
            print(f"Error adding holiday: {e}")
            return False, "Failed to add holiday"
        
    def update_holiday(self, id: int, name: str, date: str):
        try:
            holiday = self.public_holiday_repo.get_by_id(id)
            if not holiday:
                return False, "Holiday not found"
            
            holiday.name = name
            holiday.date = datetime.strptime(date, "%Y-%m-%d").date()
            self.public_holiday_repo.update(holiday)
            return True, "Public holiday updated successfully"
        except Exception as e:
            print(f"Error updating holiday: {e}")
            return False, "Failed to update holiday"
        
    def delete_holiday(self, id: int):
        try:
            holiday = self.public_holiday_repo.get_by_id(id)
            if not holiday:
                return False, "Holiday not found"
            
            self.public_holiday_repo.delete(holiday)
            return True, "Public holiday deleted successfully"
        except Exception as e:
            print(f"Error deleting holiday: {e}")
            return False, "Failed to delete holiday"

    def view_holidays(self):
        try:
            holidays = self.public_holiday_repo.get_all()
            # convert holidays to dict 
            holidays = {
                h.id: {
                    "id": h.id,
                    "name": h.name,
                    "date": h.date.strftime("%Y-%m-%d")
                }
                for h in holidays
            }
            return True, "Public holidays retrieved successfully", holidays
        except Exception as e:
            print(f"Error retrieving holidays: {e}")
            return False, "Failed to retrieve holidays", {}