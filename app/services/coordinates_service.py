from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.repositories.update_coordinates_repo import CoordinatesRepository


class CoordinatesService:
    def __init__(self, mssql_db: Session, pg_db: Session):
        self.coordinates_repo = CoordinatesRepository(mssql_db, pg_db)

    def update_coordinates(self, u_id: int, emp_id: int, x: float, y: float):
        try:
            self.coordinates_repo.update(emp_id, x, y)
            return True, "Coordinates updated successfully"
        except Exception as e:
            print(f"Error updating coordinates: {e}")
            return False, "Failed to update coordinates"