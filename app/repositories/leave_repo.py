
from app.models.user import EmpLogin, Employee
from app.models.leaves import LeaveType, LeaveAllocation, Leave
from app.models.application_status import ApplicationStatus
from sqlalchemy import Date, text, func
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime, date, timedelta
from decimal import Decimal


class LeaveRepository:
    def __init__(self, mssql_db, pg_db):
        self.mssql_db = mssql_db
        self.pg_db = pg_db

    def take_leaves(self, emp_id:int, leave_type_id:int, start_date:date, end_date:date, total_days:int, reason:str):
        try:
            # Month bounds
            month_start = func.date_trunc('month', func.current_date()).cast(Date)
            month_end = (month_start + text("INTERVAL '1 month - 1 day'")).cast(Date)

            # Overlap logic
            start = func.greatest(Leave.start_date, month_start)
            end = func.least(Leave.end_date, month_end)
            overlap_days = func.greatest(0, end - start + 1)

            # Query for already taken days in the month
            query = (
                self.pg_db.query(
                    func.coalesce(func.sum(overlap_days), 0).label("leave_days_in_month")
                )
                .filter(
                    Leave.emp_id == emp_id,
                    Leave.end_date >= month_start,   # overlap condition
                    Leave.start_date <= month_end,
                    Leave.leave_status.in_([1, 2])  # Only consider approved or pending leaves
                )
            )

            leave_days = query.scalar()
            leave_limit = 2  # Example limit per month

            # Check if new leave request fits in remaining quota
            if leave_days + total_days > leave_limit:
                remaining = leave_limit - leave_days
                return False, f"Leave limit exceeded. You can only take {remaining} more day(s) this month."
            
            # check if start or end date already exists for the employee
            existing_leave = self.pg_db.query(Leave).filter(
                Leave.emp_id == emp_id,
                Leave.leave_status.in_([1, 2]),  # Only consider approved or pending leaves
                (Leave.start_date == start_date) | (Leave.end_date == end_date) | (Leave.start_date == end_date) | (Leave.end_date == start_date)
            ).first()
            if existing_leave:
                return False, "Leave request for the specified dates already exists."


            # Insert leave request here
            new_leave = Leave(
                emp_id=emp_id,
                leave_type_id=leave_type_id,
                start_date=start_date,
                end_date=end_date,
                total_days=total_days,
                reason=reason,
                leave_status = 1,
                created_at = datetime.now()
            )
            self.pg_db.add(new_leave)
            self.pg_db.commit()

            return True, "Leave request submitted successfully"

        except SQLAlchemyError as e:
            self.pg_db.rollback()
            raise e
        
    def view_leave_type(self):
        try:
            leave_types = self.pg_db.query(LeaveType).filter(LeaveType.id != 3).all()
            result = {leave_type.id: leave_type.leave_type for leave_type in leave_types}
            return result
        except SQLAlchemyError as e:
            raise e

    def view_allocated_leaves(self, emp_id: int, year: int):
        try:
            leave_allocation = self.pg_db.query(LeaveAllocation).filter(
                LeaveAllocation.emp_id == emp_id,
                LeaveAllocation.year == year
            ).first()

            all_leaves = (
                self.pg_db.query(
                    Leave,
                    LeaveType.leave_type.label("leave_type_name"),  # select the leave type name
                    ApplicationStatus.status.label("leave_status")
                )
                .join(LeaveType, Leave.leave_type_id == LeaveType.id)
                .join(ApplicationStatus, Leave.leave_status == ApplicationStatus.id)
                .filter(
                    Leave.emp_id == emp_id,
                    Leave.created_at.between(datetime(year, 1, 1), datetime(year, 12, 31))
                )
                .order_by(Leave.created_at.desc())
                .all()
            )

            data=  {
                    "casual_count": leave_allocation.casual_count,
                    "sick_count": leave_allocation.sick_count,
                    "taken_count": leave_allocation.taken_count,
                    "leaves": [
                        {
                            "leave_id": leave.id,
                            "leave_type_id": leave.leave_type_id,
                            "leave_type_name": leave_type_name,  # include the leave type name
                            "start_date": leave.start_date,
                            "end_date": leave.end_date,
                            "total_days": leave.total_days,
                            "reason": leave.reason,
                            "created_at": leave.created_at,
                            "leave_status_id": leave.leave_status,
                            "leave_status": leave_status
                        } for leave, leave_type_name, leave_status in all_leaves
                    ]   
                } if leave_allocation else {
                    "casual_count": 0,
                    "sick_count": 0,
                    "taken_count": 0,
                    "leaves": []
                }

            return data

        except SQLAlchemyError as e:
            raise e

    def update_leave_status(self, leave_id: int, new_status: int):
        try:
            leave = self.pg_db.query(Leave).filter(Leave.id == leave_id).first()
            if not leave:
                return False, "Leave request not found."

            leave.leave_status = new_status
            self.pg_db.commit()
            return True, "Leave status updated successfully."

        except SQLAlchemyError as e:
            self.pg_db.rollback()
            raise e

    def view_dept_leaves(self, dept_ids: list, login_id:int):
        try:
            leaves = (
                self.pg_db.query(
                    Leave,
                    LeaveType.leave_type.label("leave_type_name"),  # select the leave type name
                    ApplicationStatus.status.label("leave_status"),
                    Employee.emp_name.label("employee_name")
                    )
                .join(LeaveType, Leave.leave_type_id == LeaveType.id)
                .join(Employee, Leave.emp_id == Employee.emp_id)
                .join(ApplicationStatus, Leave.leave_status == ApplicationStatus.id)
                .filter(Employee.status == 3, Employee.login_id == login_id)
                
                
            )

            if 10 not in dept_ids and 7 not in dept_ids and 0 not in dept_ids:
                leaves = leaves.filter(Employee.dept_id.in_(dept_ids))

            results = leaves.order_by(Leave.created_at.desc()).all()

            # make leaves a valid dictionary
            # leave_dict = {
            #     leave.id: {
            #         **{k: v for k, v in leave.__dict__.items() if not k.startswith("_")},
            #         "leave_type_name": leave_type_name,
            #         "leave_status": leave_status,
            #         "employee_name": employee_name
            #     }
            #     for leave, leave_type_name, leave_status, employee_name in results
            # }

            leave_dict = [
                    {
                        "id": leave.id,
                        "emp_id": leave.emp_id,
                        "leave_type_id": leave.leave_type_id,
                        "leave_type_name": leave_type_name,
                        "leave_status": leave_status,
                        "employee_name": employee_name,
                        "start_date": str(leave.start_date),
                        "end_date": str(leave.end_date),
                        "total_days": leave.total_days,
                        "reason": leave.reason,
                        "created_at": str(leave.created_at),
                    }
                    for leave, leave_type_name, leave_status, employee_name in results  # already ordered desc from DB
                ]
            

            return leave_dict
        except SQLAlchemyError as e:
            raise e
