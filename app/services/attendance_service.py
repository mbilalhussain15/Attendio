from sqlalchemy.orm import Session
from datetime import datetime, timedelta, date, time
from app.repositories.attendance_repo import AttendanceRepository
from app.repositories.user_repo import UserRepository
from app.models.attendance import Attendance, Meeting, point_deduction
from app.utils.functions import is_point_in_polygon, notifications,format_timedelta, format_timedelta_h_m, parse_shift_time
from app.repositories.overtime_repo import OvertimeRepository
import json
from decimal import Decimal


class AttendanceService:
    def __init__(self,mssql_db: Session, pg_db: Session):
        self.attendance_repo = AttendanceRepository(mssql_db, pg_db)
        self.user_repo = UserRepository(mssql_db, pg_db)
        self.overtime_repo =OvertimeRepository(mssql_db, pg_db)

    def test_noti(self, fcm_token: str, title: str, device_type_id: int):
        response = notifications(token=fcm_token, title=title, body="This is a test notification.", devices_type=device_type_id)
        if response[0] == 200:
            return True, "Notification sent successfully."
        else:
            return False, "Failed to send notification." + str(response[1])
        
    def mark_attendance(self,u_id: int, emp_id: int, x: float, y: float):
        emp = self.user_repo.get_emp_by_id(emp_id)
        point_deduction = self.attendance_repo.get_point_deduction(emp_id)
        emp_status = ''
        shift = self.attendance_repo.get_shift_time(emp_id)
        saturday = datetime.today().weekday() == 5

        if not shift:
            # by default 9 to 5
            shift_start = datetime.strptime("09:00:00", "%H:%M:%S").time()
            shift_end = datetime.strptime("17:00:00", "%H:%M:%S").time()
        else:
            shift_start = shift.shift_start
            shift_end = shift.shift_end
            # check loc

        if shift.is_off:
                return False, "Today is an off day. Attendance marking is not allowed.",emp_status
        
        is_overnight_shift = shift_end < shift_start if shift else False
        attendance_date = datetime.today().date()

        if is_overnight_shift and datetime.now().time() < (datetime.combine(datetime.today(), shift_end) + timedelta(hours=2)).time():
            attendance_date = (datetime.today() - timedelta(days=1)).date()
                    # check if attendance already marked for today
        existing_attendance = self.attendance_repo.get_attendance_by_emp_and_date(emp_id, attendance_date)

        if existing_attendance:
            print(existing_attendance.check_in + timedelta(minutes=15))
            if datetime.now() < existing_attendance.check_in + timedelta(minutes=15):
                return False, "Check-out is not allowed within 15 minutes of check-in",emp_status
            
            if existing_attendance.check_out is not None:
                return True, "Check-out already marked.",emp_status
            
            
            location_valid = self.check_location(u_id,emp_id, x, y)
            if not location_valid:
              return False, "You are outside the designated office zone.",emp_status
            
            self.attendance_repo.update_attendance(emp_id, attendance_date, datetime.now(), is_manual_out=True, coordinates_out=[str(x), str(y)])
            return True, "Check-Out marked successfully.",emp_status

        else:
           
            
            location_valid = self.check_location(u_id,emp_id, x, y)
            if not location_valid:
              return False, "You are outside the designated office zone.",emp_status
            
            else:
                now_time = datetime.now().time()
                # if current time is 1 hour after shift start mark late
                if now_time > (datetime.combine(datetime.today(), shift_start) + timedelta(minutes=point_deduction.late_hours)).time():
                    
                    emp_status = 'late'
                    
                    attendance = Attendance(
                        emp_id = emp_id,
                        check_in=datetime.now(),
                        check_out=None,
                        date=datetime.today(),
                        status="Late",
                        is_manual_in=True,
                        coordinates_in=[str(x), str(y)],
                        shift = f"{shift_start.strftime('%H:%M')} - {shift_end.strftime('%H:%M')}"
                    )
                    self.attendance_repo.insert_attendance(attendance)
                    emp_login = self.user_repo.get_active_user(emp_id)

                    response = notifications(token=emp_login.fcm_token, title="Attendance Marked", body="Your attendance has been marked late as of " + datetime.now().strftime("%Y-%m-%d %I:%M %p"), devices_type = emp_login.device_type_id)
                    if response[0] == 200:
                        print("Notification sent successfully.")
                    else:
                        pass

                else:

                    emp_status = 'on time'

                    attendance = Attendance(
                        emp_id = emp_id,
                        check_in=datetime.now(),
                        check_out=None,
                        date=datetime.today(),
                        status="On Time",
                        is_manual_in=True,
                        coordinates_in=[str(x), str(y)],
                        shift = f"{shift_start.strftime('%H:%M')} - {shift_end.strftime('%H:%M')}"
                    )
                    self.attendance_repo.insert_attendance(attendance)
                    emp_login = self.user_repo.get_active_user(emp_id)
                    response = notifications(token=emp_login.fcm_token, title="Attendance Marked", body="Your attendance has been marked at " + datetime.now().strftime("%Y-%m-%d %I:%M %p"), devices_type = emp_login.device_type_id)
                    if response[0] == 200:
                        print("Notification sent successfully.")
                    else:
                        pass
                return True, "Location verified",emp_status

    def mark_attendance_acc(self,u_id: int, emp_id: int, x: float, y: float, accuracy: float):
        emp = self.user_repo.get_emp_by_id(emp_id)
        point_deduction = self.attendance_repo.get_point_deduction(emp_id)

        shift = self.attendance_repo.get_shift_time(emp_id)
        saturday = datetime.today().weekday() == 5
        friday = datetime.today().weekday() == 4

        if not shift:
            # by default 9 to 5
            shift_start = datetime.strptime("09:00:00", "%H:%M:%S").time()
            shift_end = datetime.strptime("17:00:00", "%H:%M:%S").time()
        else:
            if emp.dept_id != 3 and emp.dept_id != 14: 
                if saturday:
                    if shift.shift_start == time(9, 0, 0) and shift.shift_end == time(17, 0, 0):
                        print('sat')
                        shift_start = datetime.strptime("09:00:00", "%H:%M:%S").time()
                        shift_end = datetime.strptime("13:00:00", "%H:%M:%S").time()

                    else:
                        # ✅ fallback: use shift's actual times
                        shift_start = shift.shift_start
                        shift_end = shift.shift_end
                else:
                    shift_start = shift.shift_start
                    shift_end = shift.shift_end
            else:
                shift_start = shift.shift_start
                shift_end = shift.shift_end
            # check loc

        is_overnight_shift = shift_end < shift_start if shift else False
        attendance_date = datetime.today().date()

        if is_overnight_shift and datetime.now().time() < (datetime.combine(datetime.today(), shift_end) + timedelta(hours=2)).time():
            attendance_date = (datetime.today() - timedelta(days=1)).date()
                    # check if attendance already marked for today
        existing_attendance = self.attendance_repo.get_attendance_by_emp_and_date(emp_id, attendance_date)

        if existing_attendance:
                
            if existing_attendance.check_out is not None:
                return True, "Check-out already marked."
            
            
            location_valid = self.check_location(u_id,emp_id, x, y)
            if not location_valid:
              return False, "You are outside the designated office zone."
            
            self.attendance_repo.update_attendance(emp_id, attendance_date, datetime.now(), is_manual_out=True, coordinates_out=[str(x), str(y)])
            return True, "Check-Out marked successfully."

        else:
            location_valid = self.check_location(u_id,emp_id, x, y)
            if not location_valid:
              return False, "You are outside the designated office zone."
            
            else:
                now_time = datetime.now().time()
                # if current time is 1 hour after shift start mark late
                if now_time > (datetime.combine(datetime.today(), shift_start) + timedelta(minutes=point_deduction.late_hours)).time():
                    attendance = Attendance(
                        emp_id = emp_id,
                        check_in=datetime.now(),
                        check_out=None,
                        date=datetime.today(),
                        status="Late",
                        is_manual_in=True,
                        coordinates_in=[str(x), str(y)],
                        shift = f"{shift_start.strftime('%H:%M')} - {shift_end.strftime('%H:%M')}"
                    )
                    attendance_rec = self.attendance_repo.insert_attendance(attendance)
                    self.attendance_repo.insert_accuracy(attendance_rec.id, accuracy)
                    emp_login = self.user_repo.get_active_user(emp_id)

                    response = notifications(token=emp_login.fcm_token, title="Attendance Marked", body="Your attendance has been marked late as of " + datetime.now().strftime("%Y-%m-%d %I:%M %p"), devices_type = emp_login.device_type_id)
                    if response[0] == 200:
                        print("Notification sent successfully.")
                    else:
                        pass

                else:
                    attendance = Attendance(
                        emp_id = emp_id,
                        check_in=datetime.now(),
                        check_out=None,
                        date=datetime.today(),
                        status="On Time",
                        is_manual_in=True,
                        coordinates_in=[str(x), str(y)],
                        shift = f"{shift_start.strftime('%H:%M')} - {shift_end.strftime('%H:%M')}"
                    )
                    attendance_rec = self.attendance_repo.insert_attendance(attendance)
                    self.attendance_repo.insert_accuracy(attendance_rec.id, accuracy)
                    emp_login = self.user_repo.get_active_user(emp_id)
                    response = notifications(token=emp_login.fcm_token, title="Attendance Marked", body="Your attendance has been marked at " + datetime.now().strftime("%Y-%m-%d %I:%M %p"), devices_type = emp_login.device_type_id)
                    if response[0] == 200:
                        print("Notification sent successfully.")
                    else:
                        pass
                return True, "Location verified within office zone."
  
    def check_location(self, u_id: int, emp_id: int, x: float, y: float):
        if x is None or y is None:
            return False 
        employee = self.user_repo.get_emp_by_id(emp_id)
        station = employee.zone_id

        zone = self.attendance_repo.get_zone(station)
        if not zone:
            return False
        print(zone.polygon,zone.office_name)
        polygon = json.loads(zone.polygon)
        # if emp_id == 10551 or emp_id == 10508:
        #     if is_point_in_polygon_check_Alisa(y, x, polygon):
        #         return True
        #     else:
        #         return False
        # else:
        if is_point_in_polygon(y, x, polygon):
            return True
        else:
            return False
        
    def is_checked_in(self, emp_id: int):

        shift = self.attendance_repo.get_shift_time(emp_id)
        saturday = datetime.today().weekday() == 5
        attendance_date = datetime.today().date()



        blacklisted = self.attendance_repo.get_blacklisted(emp_id)



        if not shift:
            # by default 9 to 5
            shift_start = datetime.strptime("09:00:00", "%H:%M:%S").time()
            shift_end = datetime.strptime("17:00:00", "%H:%M:%S").time()
        elif not shift.shift_start or not shift.shift_end:
            shift_start = datetime.strptime("09:00:00", "%H:%M:%S").time()
            shift_end = datetime.strptime("17:00:00", "%H:%M:%S").time()
        else:

            shift_start = shift.shift_start
            shift_end = shift.shift_end

        
        is_overnight_shift = shift_end < shift_start if shift else False
        
        if is_overnight_shift and datetime.now().time() < (datetime.combine(datetime.today(), shift_end) + timedelta(hours=4)).time():
            shift_end_dt = datetime.combine(datetime.today() + timedelta(days=1), shift_end)
            attendance_date = (datetime.today() - timedelta(days=1)).date()
        else:
            shift_end_dt = datetime.combine(datetime.today().date(), shift_end)

        
        shift_start_dt = datetime.combine(datetime.today().date(), shift_start)
        if emp_id == 10508:
            time1 = (datetime.combine(datetime.today(), shift_end) + timedelta(hours=4)).time()
            print(time1)
        attendance = self.attendance_repo.get_attendance_by_emp_and_date(
            emp_id,
            attendance_date
        )
        overtime = self.overtime_repo.get_overtime(attendance_date, emp_id)


        if shift and shift.is_off==False:
            if is_overnight_shift:
                shift_end_dt = datetime.combine(datetime.today() + timedelta(days=1), shift_end)
            total_working_hour = shift_end_dt - shift_start_dt
        else:
            total_working_hour = '0:0:0'

        if overtime and overtime.check_in and overtime.check_out:
            ot_td = overtime.check_out - overtime.check_in
            ot_hours = format_timedelta_h_m(ot_td)
        elif overtime and overtime.check_in and not overtime.check_out:
            ot_td = datetime.now() - overtime.check_in
            ot_hours = format_timedelta_h_m(ot_td)
        else:
            ot_hours = "-"

        if not attendance:   
            return {
                    "check_in": False,
                    "check_in_time": "-",
                    "check_out": False,
                    "check_out_time": "-",
                    "working_hour":"-",
                    "total_working_hour":format_timedelta_h_m(total_working_hour),
                    "is_off": shift.is_off if shift else False,
                    "ot_start":overtime.check_in.strftime("%H:%M") if overtime and overtime.check_in else "-",
                    "ot_end":overtime.check_out.strftime("%H:%M") if overtime and overtime.check_out else "-",
                    "ot_hours": ot_hours,
                    "blacklisted": True if blacklisted else False

                }

        td = None
        # Calculate working hours if not present
        if attendance.working_hours is not None:
            # working_hour = format_timedelta(attendance.working_hours)
            td           = attendance.working_hours
            working_hour = format_timedelta_h_m(td)
        elif attendance.check_in is not None and attendance.check_out is None:
            # Calculate difference between now and check_in
            # working_hour = format_timedelta(datetime.now() - attendance.check_in)
            td           = datetime.now() - attendance.check_in
            working_hour = format_timedelta_h_m(td)
        else:
            working_hour = "-"

        if td is not None and td.total_seconds() >= 36000:
            working_hour = "10h 00m"




        return {
            "check_in": attendance.check_in is not None,
            "check_in_time": (
                attendance.check_in.strftime("%I:%M %p")
                if attendance.check_in else "-"
            ),
            "check_out": attendance.check_out is not None,
            "check_out_time": (
                attendance.check_out.strftime("%I:%M %p")
                if attendance.check_out else "-"
            ),
            "working_hour": working_hour,
            "total_working_hour":format_timedelta_h_m(total_working_hour),
            "is_off": shift.is_off if shift else False,
            "ot_start":overtime.check_in.strftime("%H:%M") if overtime and overtime.check_in else "-",
            "ot_end":overtime.check_out.strftime("%H:%M") if overtime and overtime.check_out else "-",
            "ot_hours": ot_hours,
            "blacklisted": True if blacklisted else False


        }

    def report(self, emp_id: int, start_date: date, end_date: date):
        attendances = self.attendance_repo.get_attendance_report(emp_id, start_date, end_date)
        # report_data = []
        # total_late = 0
        # total_absent = 0
        # total_ontime = 0
        # total_leaves = 0
        # for attendance in attendances:
        #     if attendance.status == 'Late': 
        #         total_late += 1
        #     elif attendance.status == 'Absent':
        #         total_absent += 1
        #     elif attendance.status == 'On Time':
        #         total_ontime += 1
        #     elif attendance.status == 'Leave':
        #         total_leaves += 1
        #     report_data.append({
        #         "att_id":attendance.att_id,
        #         "emp_id": attendance.emp_id,
        #         "emp_name":attendance.emp_name,
        #         "dep_name":attendance.dep_name,
        #         "shift":attendance.shift,
        #         "working_hours":attendance.working_hours,
        #         "date": attendance.date,
        #         "check_in": attendance.check_in.strftime("%H:%M:%S") if attendance.check_in else "Not Marked",
        #         "check_out": attendance.check_out.strftime("%H:%M:%S") if attendance.check_out else "Not Marked",
        #         "status": attendance.status,
        #         "is_meeting":attendance.is_meeting,
        #         "is_manual_in":attendance.is_manual_in,
        #         "is_manual_out":attendance.is_manual_out,
        #         "points":attendance.points,
        #         "early_out":attendance.early_out,
        #         "is_meeting_out":attendance.is_meeting_out
        #     })
        
        # data = {"total_late":total_late,"total_absent":total_absent,"total_leaves":total_leaves,"total_ontime":total_ontime, "report_data":report_data}
        #  if attendances empty return false 
        if not attendances:
            return False, 'Data Not Found', {}   
        return True, 'Data Found Successfully',attendances
      
    def update_shift(self, emp_id: list, shift_start: str, shift_end: str,
                      day_of_week:list, filter: int, updated_by: int,
                      effective_from:date=None, effective_to:date=None,
                      assigned_shift: str = None, is_off:bool = False):
       
        # Convert time strings to datetime objects using today's date
        today = datetime.today().date()
        if shift_start == "" and shift_end == "":
            shift_start_dt = None
            shift_end_dt = None
        else:
            shift_start_dt = datetime.combine(today, datetime.strptime(shift_start, "%H:%M:%S").time())
            shift_end_dt   = datetime.combine(today, datetime.strptime(shift_end, "%H:%M:%S").time())

        # Call repository to update the DB
        success, message  = self.attendance_repo.update_shift_time(
            emp_ids=emp_id,
            shift_start=shift_start_dt,
            shift_end=shift_end_dt,
            assigned_shift=assigned_shift,
            day_of_week=day_of_week,
            is_off=is_off,
            filter=filter,
            effective_from=effective_from,
            effective_to=effective_to,
            updated_by=updated_by
        )
        # print(updated_shift)

        if success:
            return True, "Shift time updated successfully"
        
        return False, "Shift time not found or not updated"
    
    def get_shift_records(self, emp_id):
        return self.attendance_repo.get_shifts_record(emp_id=emp_id)
    
    def insert_meeting(self, emp_id: int, meeting_location: str, latitude: str, longitude: str):
        """
        Inserts an attendance record (if not already marked) and creates a meeting linked to it.
        """
        point_deduction = self.attendance_repo.get_point_deduction(emp_id)
        # 1️⃣ Get shift info
        shift = self.attendance_repo.get_shift_time(emp_id)
        emp = self.user_repo.get_emp_by_id(emp_id)
        saturday = datetime.today().weekday() == 5
        emp_status = ''

        if not shift:
            # Default shift 9:00 AM to 5:00 PM
            shift_start = datetime.strptime("09:00:00", "%H:%M:%S").time()
            shift_end = datetime.strptime("17:00:00", "%H:%M:%S").time()
        else:
            shift_start = shift.shift_start
            shift_end = shift.shift_end


        today = datetime.today().date()
        now_time = datetime.now().time()


        is_overnight_shift = shift_end < shift_start if shift else False
        attendance_date = datetime.today().date()

        if is_overnight_shift and datetime.now().time() < (datetime.combine(datetime.today(), shift_end) + timedelta(hours=2)).time():
            attendance_date = (datetime.today() - timedelta(days=1)).date()

        existing_attendance = self.attendance_repo.get_attendance_by_emp_and_date(emp_id, attendance_date)
        if existing_attendance:
                
            if existing_attendance.check_out is not None:
                return True, "Check-out already marked.",emp_status
                
            inserted_attendance = self.attendance_repo.update_attendance(emp_id, attendance_date, datetime.now(),is_manual_out=True, coordinates_out=[str(latitude), str(longitude)],is_meeting_out=True)

        else:     
            
            now_time = datetime.now().time()
            # if current time is 1 hour after shift start mark late
           
            if now_time > (datetime.combine(datetime.today(), shift_start) + timedelta(minutes=point_deduction.late_hours)).time():
                
                emp_status = 'late'
                
                attendance = Attendance(
                    emp_id = emp_id,
                    check_in=datetime.now(),
                    check_out=None,
                    date=datetime.today(),
                    status="Late",
                    is_manual_in=True,
                    is_meeting=True,
                    coordinates_in=[str(latitude), str(longitude)],
                    shift = f"{shift_start.strftime('%H:%M')} - {shift_end.strftime('%H:%M')}"
                )
                # inserted_attendance = self.attendance_repo.insert_attendance(attendance)
                inserted_attendance = self.attendance_repo.insert_attendance(attendance)
                emp_login = self.user_repo.get_active_user(emp_id)

                response = notifications(token = emp_login.fcm_token, title="Attendance Marked", body="Your attendance has been marked as late.", devices_type = emp_login.device_type_id)
                if response[0] == 200:
                    print("Notification sent successfully.")
                else:
                    print("Failed to send notification.")

            else:
                emp_status = 'on time'
                attendance = Attendance(
                    emp_id = emp_id,
                    check_in=datetime.now(),
                    check_out=None,
                    date=datetime.today(),
                    status="On Time",
                    is_manual_in=True,
                    is_meeting=True,
                    coordinates_in=[str(latitude), str(longitude)],
                    shift = f"{shift_start.strftime('%H:%M')} - {shift_end.strftime('%H:%M')}"
                )
                inserted_attendance = self.attendance_repo.insert_attendance(attendance)
                emp_login = self.user_repo.get_active_user(emp_id)
                response = notifications(token=emp_login.fcm_token, title="Attendance Marked", body="Your attendance has been marked", devices_type = emp_login.device_type_id)
                if response[0] == 200:
                    print("Notification sent successfully.")
                else:
                    print("Failed to send notification.")

        # 4️⃣ Convert latitude & longitude to Decimal
        lat = Decimal(latitude)
        lon = Decimal(longitude)

        # 5️⃣ Insert meeting record linked to attendance
        meeting = self.attendance_repo.insert_meeting(
            emp_code=emp_id,
            meeting_location=meeting_location,
            x=lat,
            y=lon,
            attendance_id=inserted_attendance.id  # Link to inserted attendance
        )

        # 6️⃣ Return response
        if meeting:
            return True, f"Meeting created successfully with ID: {meeting.id}",emp_status
        else:
            return False, "Failed to create meeting",emp_status

    def insert_meeting_acc(self, emp_id: int, meeting_location: str, latitude: str, longitude: str, accuracy: float):
        """
        Inserts an attendance record (if not already marked) and creates a meeting linked to it.
        """
        point_deduction = self.attendance_repo.get_point_deduction(emp_id)
        # 1️⃣ Get shift info
        shift = self.attendance_repo.get_shift_time(emp_id)
        emp = self.user_repo.get_emp_by_id(emp_id)
        saturday = datetime.today().weekday() == 5
        

        if not shift:
            # Default shift 9:00 AM to 5:00 PM
            shift_start = datetime.strptime("09:00:00", "%H:%M:%S").time()
            shift_end = datetime.strptime("17:00:00", "%H:%M:%S").time()
        else:
            if emp.dept_id != 3 and emp.dept_id != 14: 
                if saturday:
                        shift_start = datetime.strptime("09:00:00", "%H:%M:%S").time()
                        shift_end = datetime.strptime("13:00:00", "%H:%M:%S").time()
                else:
                    shift_start = shift.shift_start
                    shift_end = shift.shift_end
            else:
                shift_start = shift.shift_start
                shift_end = shift.shift_end


        today = datetime.today().date()
        now_time = datetime.now().time()


        is_overnight_shift = shift_end < shift_start if shift else False
        attendance_date = datetime.today().date()

        if is_overnight_shift and datetime.now().time() < (datetime.combine(datetime.today(), shift_end) + timedelta(hours=2)).time():
            attendance_date = (datetime.today() - timedelta(days=1)).date()

        existing_attendance = self.attendance_repo.get_attendance_by_emp_and_date(emp_id, attendance_date)
        if existing_attendance:
                
            if existing_attendance.check_out is not None:
                return True, "Check-out already marked."
                
            inserted_attendance = self.attendance_repo.update_attendance(emp_id, attendance_date, datetime.now(),is_manual_out=True, coordinates_out=[str(latitude), str(longitude)],is_meeting_out=True)

        else:     
            
            now_time = datetime.now().time()
            # if current time is 1 hour after shift start mark late
           
            if now_time > (datetime.combine(datetime.today(), shift_start) + timedelta(minutes=point_deduction.late_hours)).time():
                attendance = Attendance(
                    emp_id = emp_id,
                    check_in=datetime.now(),
                    check_out=None,
                    date=datetime.today(),
                    status="Late",
                    is_manual_in=True,
                    is_meeting=True,
                    coordinates_in=[str(latitude), str(longitude)],
                    shift = f"{shift_start.strftime('%H:%M')} - {shift_end.strftime('%H:%M')}"
                )
                # inserted_attendance = self.attendance_repo.insert_attendance(attendance)
                inserted_attendance = self.attendance_repo.insert_attendance(attendance)
                self.attendance_repo.insert_accuracy(inserted_attendance.id, accuracy)
                emp_login = self.user_repo.get_active_user(emp_id)

                response = notifications(token = emp_login.fcm_token, title="Attendance Marked", body="Your attendance has been marked as late.", devices_type = emp_login.device_type_id)
                if response[0] == 200:
                    print("Notification sent successfully.")
                else:
                    print("Failed to send notification.")

            else:
                attendance = Attendance(
                    emp_id = emp_id,
                    check_in=datetime.now(),
                    check_out=None,
                    date=datetime.today(),
                    status="On Time",
                    is_manual_in=True,
                    is_meeting=True,
                    coordinates_in=[str(latitude), str(longitude)],
                    shift = f"{shift_start.strftime('%H:%M')} - {shift_end.strftime('%H:%M')}"
                )
                inserted_attendance = self.attendance_repo.insert_attendance(attendance)
                self.attendance_repo.insert_accuracy(inserted_attendance.id, accuracy)
                emp_login = self.user_repo.get_active_user(emp_id)
                response = notifications(token=emp_login.fcm_token, title="Attendance Marked", body="Your attendance has been marked", devices_type = emp_login.device_type_id)
                if response[0] == 200:
                    print("Notification sent successfully.")
                else:
                    print("Failed to send notification.")

        # 4️⃣ Convert latitude & longitude to Decimal
        lat = Decimal(latitude)
        lon = Decimal(longitude)

        # 5️⃣ Insert meeting record linked to attendance
        meeting = self.attendance_repo.insert_meeting(
            emp_code=emp_id,
            meeting_location=meeting_location,
            x=lat,
            y=lon,
            attendance_id=inserted_attendance.id  # Link to inserted attendance
        )

        # 6️⃣ Return response
        if meeting:
            return True, f"Meeting created successfully with ID: {meeting.id}"
        else:
            return False, "Failed to create meeting"

    def meeting_report(self, att_id:int, emp_id:int):
        meetings = self.attendance_repo.meeting_report(att_id, emp_id)
        report_data = []
        for meeting in meetings:
            report_data.append({
                "att_id":meeting.att_id,
                "emp_id": meeting.emp_id,
                "emp_name":meeting.emp_name,
                "dep_name":meeting.dep_name,
                "meeting_location":meeting.meeting_location,
                "latitude":meeting.latitude,
                "longitude":meeting.longitude,
                "created_at": meeting.created_at,
            })

        return True, 'Data Found Successfully',report_data
    
    def edit_attendance(self, att_id,emp_id,status,check_in:datetime,check_out:datetime):
        try:
            edit = self.attendance_repo.edit_attendance(att_id,emp_id,status,check_in,check_out)
            
            if edit:
                return True, 'Attendance Updated Successfuly'
            else:
                return False, 'Attendance ID not found'
        
        except Exception as e:
            print("Error Occured: ",e)
            return False, 'Error Updating Attendance'

    def month_count(self, emp_id:int):
        months = self.attendance_repo.month_count(emp_id)
        if months:
            return True, 'Months retrieved successfully', months
        else:
            return False, 'No attendance records found for the employee', {}
        
    def monthly_summary(self, dept_ids: list,login_id:int, month:str = None):
        summary = self.attendance_repo.monthly_summary(dept_ids,login_id,month)
        if summary is None:
            return False, 'Error retrieving monthly summary', {}
        if summary == {}:
            return False, 'No data found for the specified departments', {}
        return True, 'Data Found Successfully', summary
    
    def daily_summary(self, dept_ids: list, login_id:int):
        summary = self.attendance_repo.daily_summary(dept_ids,login_id)
        if summary is None:
            return False, 'Error retrieving daily summary', {}
        if summary == {}:
            return False, 'No data found for the specified departments', {}
        return True, 'Data Found Successfully', summary

    def AttendanceDeductionReason(self, attendance_id: int):
        """Return reason text for a given attendance_id."""
        result = self.attendance_repo.view_AttendanceDeductionReason(attendance_id)
        if result:
            return True , result.reason_text
        return False , "No reason found"
    
    def blacklist(self, emp_id:int):
        return self.attendance_repo.blacklist(emp_id)
    
    def hr_mark_att(self, emp_id: int, date: date, status: str , check_in:datetime = None, check_out:datetime = None ):
        return self.attendance_repo.hr_mark_att(emp_id,date,status,check_in,check_out)