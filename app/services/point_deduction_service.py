from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.repositories.point_deduction_repo import PointDeductionRepository
import textwrap


class PointDeductionService:
    def __init__(self, mssql_db: Session, pg_db: Session):
        self.point_deduction_repo = PointDeductionRepository(mssql_db, pg_db)

    def update_point_deduction(self, emp_id: int, late_hours: int, max_working_hours: int, point_deduction_percent: int):
        try:
            if self.point_deduction_repo.update_point_deduction(emp_id, late_hours, max_working_hours, point_deduction_percent):
                return True, "Point deduction updated successfully"
            else:
                return False, "Failed to update point deduction"
        except Exception as e:
            print(f"Error updating point deduction: {e}")
            return False, "Failed to update point deduction"
    
    def view_point_deductions(self):
        try:
            data = self.point_deduction_repo.view_point_deductions()
            return True, "Point deductions retrieved successfully", data
        except Exception as e:
            print(f"Error retrieving point deductions: {e}")
            return False, "Failed to retrieve point deductions", None

    def view_point_deduction_policy(self, emp_id: int):
        try:
            points = self.point_deduction_repo.get_point_deduction(emp_id)
            if points:
                policy = textwrap.dedent(f"""
                    KPI Points & Attendance Deduction Policy

                    1. Maximum Working Hours
                    • The maximum working hours per day are {points.max_working_hours} hours.
                    • KPI points are calculated based on attendance, punctuality, and working hours within this limit.

                    2. Late Arrival Policy
                    • If an employee arrives late, KPI points will be deducted.
                    • The first {points.late_hours} minutes of lateness results in a {points.point_deduction_percent}% KPI point deduction.

                    3. Additional Hourly Late Deduction
                    • After {points.late_hours} minutes, every additional hour of lateness results in a 10% KPI deduction.

                    4. Maximum Late Deduction Limit
                    • KPI deduction is applied only up to 4 hours of lateness.
                    • After 4 hours late, no additional KPI points will be deducted.
                """).strip()
                
                return True, "Point deduction policy retrieved successfully", policy
            else:
                return False, "No point deduction policy found for the employee", None
        except Exception as e:
            print(f"Error retrieving point deduction policy: {e}")
            return False, "Failed to retrieve point deduction policy", None