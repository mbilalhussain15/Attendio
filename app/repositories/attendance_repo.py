from xmlrpc.client import boolean

from app.models.user import User, EmpLogin, Employee, Department
from app.models.shift_time import shift_time,shift_weekly_schedules, shift_time_schedules, shift_time_table
from app.models.zone import Zones
from app.models.attendance import Attendance,Meeting,point_deduction, Accuracy, AttendanceDeductionReason, Blacklist
from app.models.notification import LocationSession
from app.models.public_holiday import public_holiday
from app.utils.functions import format_timedelta_h_m
from sqlalchemy import text,func, distinct
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime, date, timedelta
from decimal import Decimal
from sqlalchemy.dialects.postgresql import insert
from collections import Counter
from app.utils.functions import format_timedelta




class AttendanceRepository:

    def __init__(self, mssql_db, pg_db):
        self.mssql_db = mssql_db
        self.pg_db = pg_db

    def get_shift_time(self, emp_id: int):
        return self.pg_db.query(shift_time).filter(shift_time.emp_id == emp_id).first()

    def get_zone(self, id: int):
        return self.pg_db.query(Zones).filter(Zones.zone_id == id).first()

    def get_attendance_by_emp_and_date(self, emp_id: int, date):
        return self.pg_db.query(Attendance).filter(Attendance.emp_id == emp_id, Attendance.date == date).first()
    
    def insert_attendance(self, attendance: Attendance):

        try:
            self.pg_db.add(attendance)
            self.pg_db.commit()
            self.pg_db.refresh(attendance)
            return attendance
        except SQLAlchemyError:
            self.pg_db.rollback()
            raise

    def view_AttendanceDeductionReason(self, attendance_id: int):
        """Get deduction reasons by attendance_id."""
        try:
            result = (
                self.pg_db.query(AttendanceDeductionReason)
                .filter(AttendanceDeductionReason.attendance_id == attendance_id)
                .order_by(AttendanceDeductionReason.deduction_id.asc())
                .first()
            )
            print(result)
            return result if result else None
        except Exception as e:
            print(e)
            return None
        
    def update_attendance(self, emp_id: int, date, check_out_time, is_manual_out=False,coordinates_in=None,coordinates_out=None,is_meeting_out=False):
        try:
            saturday = datetime.today().weekday() == 5
            shift = self.get_shift_time(emp_id)
            total_shift_hours = (datetime.combine(date, shift.shift_end) - datetime.combine(date, shift.shift_start))
            attendance = self.pg_db.query(Attendance).filter(Attendance.emp_id == emp_id, Attendance.date == date).first()
            # check if emp did 10 working hours yesterday
            yesterday = date - timedelta(days=1)
            yesterday_attendance = self.pg_db.query(Attendance).filter(Attendance.emp_id == emp_id, Attendance.date == yesterday).first()
            if attendance:
                attendance.check_out = check_out_time
                attendance.is_manual_out = is_manual_out
                attendance.is_meeting_out = is_meeting_out
                if coordinates_in is not None:
                    attendance.coordinates_in = coordinates_in
                if coordinates_out is not None:
                    attendance.coordinates_out = coordinates_out
                if attendance.check_in:
                    calc_working_hours = attendance.check_out - attendance.check_in
                    attendance.actual_w_h = calc_working_hours
                    if calc_working_hours >= timedelta(hours=10):
                        if yesterday_attendance and yesterday_attendance.working_hours and yesterday_attendance.working_hours >= timedelta(hours=10):
                            attendance.working_hours = timedelta(hours=8)
                        else:
                            attendance.working_hours = timedelta(hours=10)
                    else:
                        attendance.working_hours = calc_working_hours
                    if attendance.working_hours < total_shift_hours - timedelta(minutes=25):
                        if not saturday:
                            attendance.early_out = True

                self.pg_db.commit()
                self.pg_db.refresh(attendance)
                return attendance
            return None
        except SQLAlchemyError:
            self.pg_db.rollback()
            raise
    
    def insert_accuracy(self, att_id: int, accuracy: float):
        try:
            accuracy_record = Accuracy(att_id=att_id, accuracy=accuracy)
            self.pg_db.add(accuracy_record)
            self.pg_db.commit()
            self.pg_db.refresh(accuracy_record)
            return accuracy_record
        except SQLAlchemyError:
            self.pg_db.rollback()
            raise
               
    def get_attendance_report(self, emp_id: int, start_date: date, end_date: date):
            try:

                summary = self.pg_db.execute(
                    text("""
                        SELECT * FROM public.attendance_detail
                        WHERE emp_id = :emp_id
                        AND date BETWEEN :start_date AND :end_date
                        ORDER BY date DESC;
                    """),
                    {"emp_id": emp_id, "start_date": start_date, "end_date": end_date}
                )

                results = summary.all()

                if not results:
                    return {}

                selected_month = start_date.replace(day=1).strftime("%Y-%m-%d")
                final_kpi_query = self.pg_db.execute(
                    text("""
                        SELECT final_kpi_pct  FROM public.attendance_summary
                        WHERE month = DATE_TRUNC('month', :selected_month ::DATE)
                        AND emp_code = :emp_code
                        ORDER BY actual_kpi_points DESC
                    """),
                    {"selected_month": selected_month, "emp_code": emp_id}
                )
                final_kpi_row = final_kpi_query.first()
                final_kpi = float(final_kpi_row.final_kpi_pct) if final_kpi_row and final_kpi_row.final_kpi_pct is not None else 0.0                



                def get_status(row):
                    return row.status or "Absent"

                # -------- KPI CALCULATION --------
                valid_statuses = ["Off Day", "Public Holiday", "Leave"]

                required_kpi_point = sum(
                    (r.required_kpi or 0)
                    for r in results
                    if (r.status not in valid_statuses) and r.date != date.today()
                )

                actual_kpi_point = sum(
                    (r.points or 0)
                    for r in results
                    if (r.status not in valid_statuses) and r.date != date.today()
                )

                required_working_hours = sum(
                    (r.required_hours or 0)
                    for r in results
                    if (r.status not in valid_statuses) and r.date != date.today()
                )

                actual_working_hours = sum(
                    (r.actual_hours_decimal or 0)
                    for r in results
                    if (r.status not in valid_statuses) and r.date != date.today()
                )


                kpi_percentage = 0
                if required_kpi_point > 0:
                    kpi_percentage = (actual_kpi_point / required_kpi_point) * 100

                
                


                # -------- FORMAT ROW DATA --------
                def format_row(row):
                    r = row._asdict()

                    if r["working_hours"]:
                       r["working_hours"] = format_timedelta_h_m(r["working_hours"])
                    if r["early_out_hours"]:
                        # convert early_out_hours from decimal hours to secs
                        secs = int(r["early_out_hours"] * 3600)
                        r["early_out_hours"] = secs

                    if r["overtime_hours"]:
                        secs = int(r["overtime_hours"] * 3600)
                        r["overtime_hours"] = secs

                        
                    if (r["actual_hours_decimal"]==None):
                        r["actual_hours_decimal"] = 0.0

                    r["date"] = r["date"].strftime("%Y-%m-%d") if r.get("date") else None

                    if r["date"]:
                        day = datetime.strptime(r["date"], "%Y-%m-%d").date().weekday()

                        # Sunday
                        if day == 6:
                            r["check_in"] = r["check_in"].strftime("%H:%M:%S") if r.get("check_in") else "Off Day"
                            r["check_out"] = r["check_out"].strftime("%H:%M:%S") if r.get("check_out") else "Off Day"
                        else:
                            r["check_in"] = r["check_in"].strftime("%H:%M:%S") if r.get("check_in") else "Not Marked"
                            r["check_out"] = r["check_out"].strftime("%H:%M:%S") if r.get("check_out") else "Not Marked"

                    return r

                def get_grade(percentage):
                    if percentage >= 90:
                        return "A"
                    elif percentage >= 80:
                        return "B"
                    elif percentage >= 70:
                        return "C"
                    elif percentage >= 60:
                        return "D"
                    else:
                        return "F"
                
                
                STATUSES = {
                    "On Time": "total_ontime",
                    "Absent": "total_absent",
                    "Late": "total_late",
                }
                grade = get_grade(kpi_percentage)
                data = {
                    "total": len(results),
                    **{
                        label: sum(1 for r in results if get_status(r) == status)
                        for status, label in STATUSES.items()
                    },
                    "report_data": [format_row(r) for r in results],
                    "required_kpi": int(required_kpi_point),
                    "actual_kpi_point": int(actual_kpi_point),
                    "required_working_hours": int(required_working_hours),
                    "actual_working_hours": int(actual_working_hours),
                    "final_kpi_point": float(final_kpi),
                    "grade": grade
                }

                return data

            except SQLAlchemyError as e:
                print("Error Occurred:", e)
                return None
    
    def update_shift_time(
        self,
        emp_ids: list,
        shift_start,
        shift_end,
        filter:int,
        updated_by:int,
        day_of_week: list,
        effective_from:date=None,
        effective_to:date=None,
        assigned_shift: str = None,
        is_off: bool = False
    ):
        try:
            now = datetime.now()

            for emp_id in emp_ids:
                if filter == 1 or filter == 3:
                    for day in day_of_week:
                        existing_shift = (
                            self.pg_db
                            .query(shift_weekly_schedules)
                            .filter(
                                shift_weekly_schedules.emp_id == emp_id,
                                shift_weekly_schedules.day_of_week == day
                            )
                            .first()
                        )

                        if existing_shift:
                            if is_off:
                                existing_shift.is_off = True
                                existing_shift.shift_start = None
                                existing_shift.shift_end = None
                                existing_shift.assigned_shift = assigned_shift
                                existing_shift.modification_date = now
                                existing_shift.is_off = True
                            else:
                                existing_shift.shift_start = shift_start
                                existing_shift.shift_end = shift_end
                                existing_shift.assigned_shift = assigned_shift
                                existing_shift.modification_date = now
                                existing_shift.is_off = False
                                existing_shift.updated_by = updated_by
                        else:
                            if is_off:
                                new_shift = shift_weekly_schedules(
                                    emp_id=emp_id,
                                    shift_start=None,
                                    shift_end=None,
                                    creation_date=now,
                                    assigned_shift=assigned_shift,
                                    day_of_week=day,
                                    is_off=True,
                                    updated_by=updated_by
                                )
                            else:
                                new_shift = shift_weekly_schedules(
                                    emp_id=emp_id,
                                    shift_start=shift_start,
                                    shift_end=shift_end,
                                    creation_date=now,
                                    assigned_shift=assigned_shift,
                                    day_of_week=day,
                                    is_off=False,
                                    updated_by=updated_by
                                )
                            self.pg_db.add(new_shift)

                elif filter == 2:
                    shift = (
                        self.pg_db
                        .query(shift_time_schedules)
                        .filter(shift_time_schedules.emp_id == emp_id)
                        .first()
                    )

                    if not shift:
                        # insert
                        new_shift = shift_time_schedules(
                            emp_id=emp_id, 
                            shift_start=shift_start,
                            shift_end=shift_end,
                            creation_date=datetime.now(),
                            assigned_shift=assigned_shift,
                            effective_from=effective_from,
                            effective_to=effective_to,
                            updated_by = updated_by
                        )
                        self.pg_db.add(new_shift)
                        # self.pg_db.commit()
                        # self.pg_db.refresh(new_shift)

                    else:
                        # update
                        shift.shift_start = shift_start
                        shift.shift_end = shift_end
                        shift.assigned_shift = assigned_shift
                        shift.modification_date = datetime.now()
                        shift.effective_from = effective_from
                        shift.effective_to = effective_to
                        shift.updated_by = updated_by
                        # self.pg_db.commit()
                        # self.pg_db.refresh(shift)



            # commit once
            self.pg_db.commit()
            return True, "Shift updated successfully"

        except SQLAlchemyError as e:
            self.pg_db.rollback()
            return False, f"Error updating shift: {str(e)}" 

    def model_to_dict(self, obj):
        return {
            c.key: getattr(obj, c.key)
            for c in obj.__mapper__.column_attrs
        }

    def get_shifts_record(self, emp_id:int):
        try:
            weekly_shifts = self.pg_db.query(
                    shift_weekly_schedules,
                    Employee.emp_name
                ).outerjoin(
                    Employee,
                    Employee.emp_id == shift_weekly_schedules.updated_by
                ).filter(
                    shift_weekly_schedules.emp_id == emp_id
                ).all()

            roster_shifts = self.pg_db.query(
                    shift_time_schedules,
                    Employee.emp_name
                ).outerjoin(
                    Employee,
                    Employee.emp_id == shift_time_schedules.updated_by
                ).filter(shift_time_schedules.emp_id == emp_id
                ).all()

            return True, "Shift Records Fetched", {
                "weekly_shifts":  [{
                            **self.model_to_dict(shift),
                            "updated_by_name": emp_name
                        }
                        for shift, emp_name in weekly_shifts],
                "roster_shifts":   [{
                            **self.model_to_dict(shift),
                            "updated_by_name": emp_name
                        }
                        for shift, emp_name in roster_shifts]
            }
        except SQLAlchemyError as e:
            print("Error Occurred:", e)
            return False, 'Error Fetching Shifts', {}

    def insert_meeting(self, emp_code: int, meeting_location: str, x: Decimal, y: Decimal, attendance_id: int):
       
        try:
            meeting = Meeting(
                emp_id=emp_code,
                meeting_location=meeting_location,
                latitude=x,
                longitude=y,
                attendance_id=attendance_id,   
                creation_at=datetime.now()
            )

            self.pg_db.add(meeting)
            self.pg_db.commit()
            self.pg_db.refresh(meeting)

            return meeting

        except SQLAlchemyError as e:
            self.pg_db.rollback()
            raise e

    def meeting_report(self, att_id:int, emp_id: int):
        return (
            self.pg_db.query(
                Meeting.attendance_id.label("att_id"),
                Employee.emp_id.label("emp_id"),
                Employee.emp_name.label("emp_name"),
                Department.dep_name.label("dep_name"),
                Meeting.meeting_location.label("meeting_location"),
                Meeting.latitude.label("latitude"),
                Meeting.longitude.label("longitude"),
                Meeting.creation_at.label("created_at"),
            )
            .outerjoin(Employee, Employee.emp_id == Meeting.emp_id)
            .outerjoin(Department, Department.dep_id == Employee.dept_id)
            .filter(
                Meeting.emp_id == emp_id,
                Meeting.attendance_id == att_id
            )
            .all()   # or .one_or_none()
        )
    
    def edit_attendance(self, att_id,emp_id,status,check_in:datetime,check_out:datetime):
        try:
            attendance = self.pg_db.query(Attendance).filter(Attendance.id == att_id, Attendance.emp_id == emp_id).first()
            if not attendance:
                return False
            
            if isinstance(check_in, str):
                check_in = datetime.fromisoformat(check_in)
          # check_out = datetime.combine(attendance.date, check_out_time)
            
            attendance.status = status
            attendance.check_in = check_in
            
            if isinstance(check_out, str):
                check_out = datetime.fromisoformat(check_out)      
                attendance.check_out = check_out
                attendance.working_hours = attendance.check_out - attendance.check_in

            self.pg_db.commit()
            self.pg_db.refresh(attendance)

            return True

        except SQLAlchemyError as e:
            self.pg_db.rollback()
            raise e
        
    def get_location_session(self, emp_id: int):
        return self.pg_db.query(LocationSession).filter(LocationSession.emp_id == emp_id).first()

    def upsert_location_session(self, emp_id, values: dict):
        stmt = insert(LocationSession).values(
            emp_id=emp_id,
            **values
        )

        stmt = stmt.on_conflict_do_update(
            index_elements=["emp_id"],
            set_=values
        )

        self.pg_db.execute(stmt)
        self.pg_db.commit()

    def get_public_holidays(self, date):
        return self.pg_db.query(public_holiday).filter(public_holiday.date == date).first()

    def get_point_deduction(self, emp_id: int):
        return self.pg_db.query(point_deduction).filter(point_deduction.emp_id == emp_id).first()
    
    def month_count(self, emp_id: int):
        try:
            month_col = func.date_trunc('month', Attendance.date).label('month')

            months = self.pg_db.query(month_col).filter(
                Attendance.emp_id == emp_id
            ).group_by(month_col).order_by(
                month_col.desc()
            ).all()

            month_dict = {}
            # sample of month_dict = {janyary 2025: st: 2025-01-01, end: 2025-01-31}
            if not months:
                return None
            for m in months:
                month_start = m.month
                month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
                month_dict[month_start.strftime("%B %Y")] = {
                    "start": month_start.date(),
                    "end": month_end.date()
                }
            return month_dict
        except SQLAlchemyError as e:
             print("Error Occured: ",e)
             return None

    def monthly_summary(self, dept_ids: list, login_id: int, month: str = None):
        try:
            is_privileged = 10 in dept_ids or 7 in dept_ids or 0 in dept_ids
            is_admin = login_id == 1
            is_empty = not dept_ids


            # ── Fetch available months ──
            if (is_empty or is_privileged) and not is_admin :
                result = self.pg_db.execute(
                    text("""
                        SELECT DISTINCT month, month_name
                        FROM public.attendance_summary
                        WHERE loginid = :login_id AND month IS NOT NULL
                        ORDER BY month DESC
                    """),
                    {"login_id": login_id}
                )
            elif is_admin:
                result = self.pg_db.execute(
                    text("""
                        SELECT DISTINCT month, month_name
                        FROM public.attendance_summary
                        WHERE month IS NOT NULL
                        ORDER BY month DESC
                    """),
                    {"login_id": login_id}
                )
            else:
                result = self.pg_db.execute(
                    text("""
                        SELECT DISTINCT month, month_name
                        FROM public.attendance_summary
                        WHERE dept_id = ANY(:dept_ids)
                        AND loginid = :login_id AND month IS NOT NULL
                        ORDER BY month DESC
                    """),
                    {"dept_ids": dept_ids, "login_id": login_id}
                )

            months = [{"month": r._asdict()["month"].strftime("%Y-%m-%d"), "month_name": r._asdict()["month_name"]} for r in result.all()]

            # ── Determine which month's data to fetch ──
            selected_month = month if month else datetime.now().replace(day=1).date().strftime("%Y-%m-%d")

            if (is_empty or is_privileged) and not is_admin:
                summary = self.pg_db.execute(
                    text("""
                        SELECT * FROM public.attendance_summary
                        WHERE month = DATE_TRUNC('month', :selected_month ::DATE)
                        AND loginid = :login_id
                        ORDER BY actual_kpi_points DESC
                    """),
                    {"selected_month": selected_month, "login_id": login_id}
                )
            elif is_admin:
                summary = self.pg_db.execute(
                    text("""
                        SELECT * FROM public.attendance_summary
                        WHERE month = DATE_TRUNC('month', :selected_month ::DATE)
                        ORDER BY actual_kpi_points DESC
                    """),
                    {"selected_month": selected_month, "login_id": login_id}
                )
            else:
                summary = self.pg_db.execute(
                    text("""
                        SELECT * FROM public.attendance_summary
                        WHERE dept_id = ANY(:dept_ids)
                        AND month = DATE_TRUNC('month', :selected_month ::DATE)
                        AND loginid = :login_id
                        ORDER BY actual_kpi_points DESC
                    """),
                    {"dept_ids": dept_ids, "selected_month": selected_month, "login_id": login_id}
                )

            data = [r._asdict() for r in summary.all()]

            return {"months": months, "data": data}

        except SQLAlchemyError as e:
            print("Error Occurred:", e)
            return False, str(e), None
    
    def daily_summary(self, dept_ids: list, login_id: int):
        try:
            query = (
                self.pg_db.query(
                    Employee.emp_id.label("emp_id"),
                    Employee.emp_name.label("emp_name"),
                    Employee.emp_station.label("emp_station"),
                    shift_time.assigned_shift.label("assigned_shift"),
                    shift_time.shift_start.label("shift_start"),
                    Department.dep_name.label("dep_name"),
                    Attendance.check_in.label("check_in"),
                    Attendance.check_out.label("check_out"),
                    Attendance.working_hours.label("working_hours"),
                    Attendance.status.label("status"),
                    Attendance.shift.label("shift"),
                    Attendance.date.label("date"),
                    Attendance.is_meeting.label("is_meeting"),
                    Attendance.is_meeting_out.label("is_meeting_out"),
                    Attendance.is_manual_in.label("is_manual_in"),
                    Attendance.coordinates_in.label("coordinates_in"),
                    Attendance.coordinates_out.label("coordinates_out"),
                    Meeting.meeting_location.label("meeting_location"),
                    EmpLogin.is_active.label("is_active"),


                )
                .outerjoin(EmpLogin, Employee.emp_id == EmpLogin.emp_id)
                .outerjoin(Department, Employee.dept_id == Department.dep_id)
                .outerjoin(shift_time, Employee.emp_id == shift_time.emp_id)
                .outerjoin(Attendance, (Employee.emp_id == Attendance.emp_id) & 
                                    (Attendance.date == datetime.now().date()))  # 👈 moved here
                .outerjoin(Meeting, Meeting.attendance_id == Attendance.id)
                .filter(Employee.status == 3)
                .filter(EmpLogin.is_active == True)
                .order_by(Attendance.id.desc())
                
            )

            
            is_empty = not dept_ids
            is_privileged = 10 in dept_ids or 7 in dept_ids or 0 in dept_ids
            is_admin = login_id == 1

            #     # 🚀 If dept_ids contains 10 or 7 → return all departments
            # if 10 not in dept_ids and 7 not in dept_ids:
            #         query = query.filter(Employee.dept_id.in_(dept_ids), Employee.login_id == login_id)
            total_employees = self.pg_db.query(func.count(Employee.emp_id)).filter(Employee.status == 3).scalar()

            if (is_empty or is_privileged) and not is_admin:
                query = query.filter(Employee.login_id == login_id)
                total_employees = self.pg_db.query(func.count(Employee.emp_id)).filter(Employee.status == 3, Employee.login_id == login_id).scalar()
            elif not is_admin:
                query = query.filter(Employee.dept_id.in_(dept_ids), Employee.login_id == login_id)
                total_employees = self.pg_db.query(func.count(Employee.emp_id)).filter(Employee.status == 3, Employee.login_id == login_id).scalar()


            # results = query.all()
            # if not results:
            #     return {}

            STATUSES = ["On Time", "Absent", "Late"]  # whatever your statuses are

            results = query.all()

            # normalize None to "Absent"
            def get_status(row): 
                if not row.status:
                    if row.shift_start and row.shift_start < datetime.now().time():
                        return "Absent"
                else:
                    return row.status

            data = {
                "total": total_employees,
                # count total active employees
                "total_active": sum(1 for r in results if r.is_active),
                "total_outside_zone":sum(1 for r in results if r.is_meeting_out == True or r.is_meeting == True),
                **{f"total {s}": sum(1 for r in results if get_status(r) == s) for s in STATUSES},
                **{s: [
                    {**r._asdict(), "status": get_status(r)} 
                    for r in results if get_status(r) == s
                ] for s in STATUSES},
                **{"outside_zone": [{**r._asdict()} for r in results if r.is_meeting_out == True or r.is_meeting == True]}
            }
            return data

        except SQLAlchemyError as e:
            print("Error Occurred:", e)
            return None
        
    def blacklist(self, emp_id:int):
        try:
            existing_record = (self.pg_db.query(Blacklist).filter(
                                Blacklist.emp_id == emp_id).first())
            if existing_record:
                return False, "Employee is already blacklisted"
            blacklist = Blacklist(
                emp_id=emp_id, 
                created_at=datetime.now()
            )

            self.pg_db.add(blacklist)
            self.pg_db.commit()
            self.pg_db.refresh(blacklist)

            return True, "Employee added to Blacklist"
        
        except SQLAlchemyError as e:
            print("Error Occurred:", e)
            return False, "Error Occured"
        
    def get_blacklisted(self, emp_id):
        return self.pg_db.query(Blacklist).filter(Blacklist.emp_id == emp_id).first()

    def remove_blacklisted(self,emp_id):
        try:
            is_listed = self.pg_db.query(Blacklist).filter(Blacklist.emp_id == emp_id).first()
            self.pg_db.delete(is_listed)
            self.pg_db.commit()
            return True, "Removed successfully"
        except SQLAlchemyError as e:
            self.pg_db.rollback()
            return False, f"Error Removing from Blacklist: {str(e)}"
        
    def hr_mark_att(self, emp_id: int, date: date, status: str , check_in:datetime = None, check_out:datetime = None ):

        shift = self.get_shift_time(emp_id)
        existing_attendance = self.get_attendance_by_emp_and_date(emp_id, date)
        if existing_attendance:
            return False, "Attendance already exists."
        
        if not shift:
            # by default 9 to 5
            shift_start = datetime.strptime("09:00:00", "%H:%M:%S").time()
            shift_end = datetime.strptime("17:00:00", "%H:%M:%S").time()
        else:
            shift_start = shift.shift_start
            shift_end = shift.shift_end
            # check loc

        if shift.is_off:
            return False, "Can not mark attendance on Off Day."
        
        try:
            attendance = Attendance(
                emp_id = emp_id,
                check_in = check_in,
                check_out = check_out,
                date = date,
                status = status,
                is_manual_in = False,
                coordinates_in = [str(0), str(0)],
                shift = f"{shift_start.strftime('%H:%M')} - {shift_end.strftime('%H:%M')}"
            )
            self.insert_attendance(attendance)
            return True, "Attendance Marked Successfully."
        except SQLAlchemyError:
            return False, "Error Inserting Attendance."


            
        
