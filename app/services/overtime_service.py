from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.repositories.overtime_repo import OvertimeRepository
from app.repositories.user_repo import UserRepository
from app.repositories.notification_repo import NotificationRepository
from app.utils.functions import notifications,format_timedelta, Geolocation
from app.models.overtime import Overtime


class OvertimeService:
    def __init__(self, mssql_db: Session, pg_db: Session):
        self.overtime_repo = OvertimeRepository(mssql_db, pg_db)

    def add(self, emp_id: int, duration:int, reason: str, x: float, y: float):
        # Calculate the duration of the overtime
        overtime_date = datetime.now().date()
        check_in = datetime.now()
        check_out = check_in + timedelta(hours=duration)

        # Create a new Overtime instance
        new_overtime = Overtime(
            emp_id=emp_id,
            overtime_date=overtime_date,
            check_in=check_in,
            check_out=check_out,
            status=1,  #  1 means 'Pending'
            reason=reason,
            coordinates=[str(x), str(y)],
            created_at=datetime.now()
        )

        # Add the new overtime record to the database
        overtime = self.overtime_repo.add(new_overtime)
        if overtime:
            return True, "Overtime request added successfully"
        return False, "Failed to add overtime request"
    
    def view(self, emp_id: int):
        overtime_list = self.overtime_repo.view(emp_id)

        if not overtime_list:
            return False, "No overtime records found", []

        overtime_data = []

        for overtime, status in overtime_list:  # ✅ unpack here

            location = None
            if overtime.coordinates and len(overtime.coordinates) >= 2:
                location = Geolocation(
                    float(overtime.coordinates[0]),
                    float(overtime.coordinates[1])
                )

            overtime_dict = {
                "id": overtime.id,
                "emp_id": overtime.emp_id,
                "overtime_date": overtime.overtime_date,
                "check_in": overtime.check_in,
                "check_out": overtime.check_out,
                "status": status,  # ✅ now correct
                "reason": overtime.reason,
                "location": location,
                "created_at": overtime.created_at
            }

            overtime_data.append(overtime_dict)

        return True, "Overtime records retrieved successfully", overtime_data