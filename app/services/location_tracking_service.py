from app.utils.functions import notifications, is_point_in_polygon, parse_shift_time
from app.repositories.user_repo import UserRepository
from app.repositories.attendance_repo import AttendanceRepository
from app.repositories.notification_repo import NotificationRepository

from sqlalchemy.orm import Session
from datetime import datetime, timedelta, date, time
from app.models.attendance import Attendance
import json
import logging


logger = logging.getLogger("location_service")


class LocationTrackingService:

    def __init__(self,mssql_db: Session, pg_db: Session):
        self.user_repo = UserRepository(mssql_db, pg_db)
        self.attendance_repo = AttendanceRepository(mssql_db, pg_db)
        self.noti_repo = NotificationRepository(mssql_db, pg_db)


    async def notification_and_update(self):

        logger.info("Starting notification_and_update")
        holidays = self.attendance_repo.get_public_holidays(datetime.today().date())
        sunday = datetime.today().weekday() == 6
        if holidays or sunday:
            logger.info("Today is a holiday or Sunday, skipping attendance marking.")
            return
        emp_data =  self.user_repo.get_logged_in_user()

        for emp in emp_data:

            session = self.attendance_repo.get_location_session(emp.emp_id)
            shift = self.attendance_repo.get_shift_time(emp.emp_id)
            now = datetime.now()
            now_time = datetime.now().time()
            existing_attendance = self.attendance_repo.get_attendance_by_emp_and_date(emp.emp_id, datetime.today().date())
            is_overnight_shift = shift.shift_end < shift.shift_start if shift else False
            attendance_date = datetime.today().date()
            if is_overnight_shift and now_time < shift.shift_end:
                attendance_date = (datetime.today() - timedelta(days=1)).date()
            if (not session):
                
                    try:
                        values={
                            "status": "Active",
                            "ended_at": None,
                            "stop_reason": None,
                            "last_notification": datetime.now()
                            }
                        
                        if not session:
                            values["started_at"] = datetime.now()
                            
                        self.attendance_repo.upsert_location_session(
                            emp_id=emp.emp_id,
                            values=values)
                        
                        response = notifications(token=emp.fcm_token, title="location_update", body="acknowledge", devices_type = emp.device_type_id)
                        if response[0] == 200:
                            logger.info(f"Notification sent successfully to emp_id={emp.emp_id}")
                            
                        else:
                            logger.warning(f"Notification failed for emp_id={emp.emp_id}")
                            
                    except Exception as e:
                        logger.exception(f"Error sending notification to emp_id={emp.emp_id}")
            
            elif (session.status == "Stopped" and session.ended_at.date() != attendance_date) and shift and now_time >= shift.shift_start:
                
                    try:
                        values={
                            "status": "Active",
                            "ended_at": None,
                            "stop_reason": None,
                            "last_notification": now
                            }
                        
                        if not session:
                            values["started_at"] = now
                            
                        self.attendance_repo.upsert_location_session(
                            emp_id=emp.emp_id,
                            values=values)
                        
                        response = notifications(token=emp.fcm_token, title="location_update", body="acknowledge", devices_type = emp.device_type_id)
                        if response[0] == 200:
                            logger.info(f"Notification sent successfully to emp_id={emp.emp_id}")
                            
                        else:
                            logger.warning(f"Notification failed for emp_id={emp.emp_id}")
                            
                    except Exception as e:
                        logger.exception(f"Error sending notification to emp_id={emp.emp_id}")

            elif session and session.status == "Active":
            
                if existing_attendance is None:
                    try:
                        response = notifications(token=emp.fcm_token, title="location_update", body="acknowledge", devices_type = emp.device_type_id)
                        
                        if response[0] == 200:
                            self.attendance_repo.upsert_location_session(
                                emp_id=emp.emp_id,
                                values={
                                    "last_notification": now
                                }
                            )
                            logger.info(f"Notification sent successfully to emp_id={emp.emp_id}")
                            
                        else:
                            logger.warning(f"Notification failed for emp_id={emp.emp_id}")
                            
                    except Exception as e:
                        logger.exception(f"Error sending notification to emp_id={emp.emp_id}")

                if existing_attendance and existing_attendance.check_out is not None:

                    self.attendance_repo.upsert_location_session(
                            emp_id=emp.emp_id,
                            values={
                                "status": "Stopped",
                                "ended_at": now,
                                "stop_reason": "CHECKOUT"
                            }
                        )
                    
                elif shift and now_time >= shift.shift_end:   
                    try:
                        response = notifications(token=emp.fcm_token, title="location_update", body="acknowledge", devices_type = emp.device_type_id)
                        
                        if response[0] == 200:
                            self.attendance_repo.upsert_location_session(
                                emp_id=emp.emp_id,
                                values={
                                    "last_notification": now
                                }
                            )
                            logger.info(f"Notification sent successfully to emp_id={emp.emp_id}")
                            
                        else:
                            logger.warning(f"Notification failed for emp_id={emp.emp_id}")
                            
                    except Exception as e:
                        logger.exception(f"Error sending notification to emp_id={emp.emp_id}")

                elif session.last_notification is None or now - session.last_notification >= timedelta(minutes=15):
                    
                    try:
                        response = notifications(token=emp.fcm_token, title="location_update", body="acknowledge", devices_type = emp.device_type_id)
                        
                        if response[0] == 200:
                            self.attendance_repo.upsert_location_session(
                                emp_id=emp.emp_id,
                                values={
                                    "last_notification": now
                                }
                            )
                            logger.info(f"Notification sent successfully to emp_id={emp.emp_id}")
                            
                        else:
                            logger.warning(f"Notification failed for emp_id={emp.emp_id}")
                            
                    except Exception as e:
                        logger.exception(f"Error sending notification to emp_id={emp.emp_id}")

    async def track_and_mark(self):
        logger.info("Starting track_and_mark")

        emp_data =  self.user_repo.get_logged_in_user()

        holidays = self.attendance_repo.get_public_holidays(datetime.today().date())
        sunday = datetime.today().weekday() == 6
        saturday = datetime.today().weekday() == 5
        friday = datetime.today().weekday() == 4
        
        if holidays or sunday:
            logger.info("Today is a holiday or Sunday, skipping attendance marking.")
            return
        
        for emp in emp_data:
            now = datetime.now()
            now_time = datetime.now().time()
            # print("inside attendence check for emp.id",emp.emp_id)
            emp_detail = self.user_repo.get_emp_by_id(emp.emp_id)
            shift = self.attendance_repo.get_shift_time(emp.emp_id)
            if not shift:
                # by default 9 to 5
                shift_start = datetime.strptime("09:00:00", "%H:%M:%S").time()
                shift_end = datetime.strptime("17:00:00", "%H:%M:%S").time()
            elif shift.is_off:
                continue
            else:
                shift_start = shift.shift_start
                shift_end = shift.shift_end

            is_overnight_shift = shift_end < shift_start if shift else False
            attendance_date = datetime.today().date()
            if is_overnight_shift and now_time < shift_end:
                attendance_date = (datetime.today() - timedelta(days=1)).date()

            existing_attendance = self.attendance_repo.get_attendance_by_emp_and_date(emp.emp_id, attendance_date)
            if existing_attendance:
                    
                    if existing_attendance.check_in is not None and existing_attendance.check_out is None:
                        self.check_out_notification(emp, shift_start, shift_end, existing_attendance, now)



                    # AUTO CHECK OUT MARKING CODE COMMENTED AS PER NEW REQUIREMENTS
                        # if not location_valid:

                        #     emp_login = self.user_repo.get_active_user(emp.emp_id)

                        #     if emp_login and emp_login.last_reporting:
                        #         if emp_login.last_reporting >= datetime.now() - timedelta(minutes=20):      
                        #             self.attendance_repo.update_attendance(emp.emp_id,date.today(),datetime.now(),is_manual_out=False, coordinates_out=[str(emp.x), str(emp.y)])
                                    
                        #             response = notifications(
                        #             token=emp.fcm_token,
                        #             title="Check-Out Marked",
                        #             body="Automated Check-out marked at " +  now.strftime("%Y-%m-%d %I:%M %p"),
                        #             devices_type=emp.device_type_id
                        #             )

                        #             # Log it
                        #             try:
                        #                 self.noti_repo.insert_notification(
                        #                 emp_id=emp.emp_id,
                        #                 title="Check-Out Marked",
                        #                 body="Automated Check-out marked at " +  now.strftime("%Y-%m-%d %I:%M %p"),
                        #                 response=response[0]
                        #             )       
                        #             except Exception as e:
                        #                 print("Insertion Failed. Error Occurred: ",e)  

            else:
                if is_overnight_shift and now_time < shift_end:
                    logger.info(f"Overnight shift after hours for emp_id={emp.emp_id}, no new attendance to mark")
                    continue
              
                if now_time >= shift_start:
                    NOTIFICATION_STAGES = {
                        15: "Your shift started 15 minutes ago. Please reach your office location.",
                        30: "Your shift started 30 minutes ago. Please reach your office location.",
                        45: "Your shift started 45 minutes ago. Please reach your office location.",
                        60: "Your shift started 60 minutes ago. Please reach your office location."
                    }

                    # location_valid = self.check_location(emp.u_id,emp.emp_id, emp.x, emp.y)

                    # if not location_valid:
                        # pass
                    shift_start_dt = datetime.combine(date.today(), shift_start)

                    if now < shift_start_dt:
                        shift_start_dt = shift_start_dt - timedelta(days=1)

                    minutes_passed = (now - shift_start_dt).total_seconds() / 60
                    
                    stage_to_send = None

                    for stage in [15, 30, 45, 60]:
                        if minutes_passed >= stage:
                            stage_to_send = stage

                    if not stage_to_send:
                        continue

                        # Check DB → already sent?
                    if self.noti_repo.last_sent_notifcation(
                        emp.emp_id, stage_to_send, 'check_in'
                    ):
                        continue

                    # Send notification
                    title = f"Shift Started"
                    body = NOTIFICATION_STAGES[stage_to_send]

                    response = notifications(
                        token=emp.fcm_token,
                        title=title,
                        body=body,
                        devices_type=emp.device_type_id
                    )

                    # Log it
                    try:
                        self.noti_repo.insert_notification(
                            emp_id=emp.emp_id,
                            title=title,
                            body=body,
                            response=response[0]
                        )       
                    except Exception as e:
                        print("Insertion Failed. Error Occurred: ",e)                     

                    # else:
                    #     pass
                        # emp_login = self.user_repo.get_active_user(emp.emp_id)
                        # if emp_login and emp_login.last_reporting:
                        #     if emp_login.last_reporting >= datetime.now() - timedelta(minutes=15):       

                        #         # if current time is 1 hour after shift start mark late
                        #         if now_time > (datetime.combine(datetime.today(), shift.shift_start) + timedelta(minutes=30)).time():
                        #             print("marking attendance",emp.emp_id)
                        #             attendance = Attendance(
                        #                 emp_id = emp.emp_id,
                        #                 check_in=datetime.now(),
                        #                 check_out=None,
                        #                 date=datetime.today(),
                        #                 status="Late",
                        #                 is_manual_in=False,
                        #                 shift = f"{shift.shift_start.strftime('%H:%M')} - {shift.shift_end.strftime('%H:%M')}"
                        #             )
                        #             self.attendance_repo.insert_attendance(attendance)
                                    

                        #             response = notifications(token=emp_login.fcm_token, title="Attendance Marked", body="Your attendance has been marked late as of " + now.strftime("%Y-%m-%d %I:%M %p"), devices_type = emp_login.device_type_id)
                        #             try:
                        #                 self.noti_repo.insert_notification(emp.emp_id,"Attendance Marked","Your attendance has been marked late as of " + now.strftime("%Y-%m-%d %I:%M %p"),response[0])
                        #             except Exception as e:
                        #                 print("Insertion Failed. Error Occurred: ",e)  
                        #         else:
                        #             print("marking attendance",emp.emp_id)
                        #             attendance = Attendance(
                        #                 emp_id = emp.emp_id,
                        #                 check_in=datetime.now(),
                        #                 check_out=None,
                        #                 date=datetime.today(),
                        #                 status="On Time",
                        #                 is_manual_in=False,
                        #                 shift = f"{shift.shift_start.strftime('%H:%M')} - {shift.shift_end.strftime('%H:%M')}"
                        #             )
                        #             self.attendance_repo.insert_attendance(attendance)
                                    
                        #             response = notifications(token=emp_login.fcm_token, title="Attendance Marked", body="Your attendance has been marked at " + now.strftime("%Y-%m-%d %I:%M %p"), devices_type = emp_login.device_type_id)
                        #             if response[0] == 200:
                        #                 logger.info(f"Attendance notification sent to emp_id={emp.emp_id}")
                        #                 self.noti_repo.insert_notification(emp.emp_id,"Attendance Marked","Your attendance has been marked at "+ now.strftime("%Y-%m-%d %I:%M %p"),response[0])

                        #             else:
                        #                 self.noti_repo.insert_notification(emp.emp_id,"Attendance Marked","Your attendance has been marked at "+ now.strftime("%Y-%m-%d %I:%M %p"),response[0])
                        #     else:   
                        #         logger.info(f"No recent location report for emp_id={emp.emp_id}, skipping attendance marking.")         
                        # else:
                        #     logger.info(f"No recent location report for emp_id={emp.emp_id}, skipping attendance marking.")

                            
    def check_location(self, u_id: int, emp_id: int, x: float, y: float):
        if x is None or y is None:
            return False 
        employee = self.user_repo.get_emp_by_id(emp_id)
        station = employee.emp_station

        zone = self.attendance_repo.get_zone(station)
        if not zone:
            return False
        print(zone.polygon,zone.office_name)
        polygon = json.loads(zone.polygon)
        if is_point_in_polygon(y, x, polygon):
            return True
        else:
            return False                


    def check_out_notification(self, emp, shift_start, shift_end, existing_attendance, now):

        today = datetime.today().date()

        shift_start_dt = datetime.combine(today, shift_start)
        
        # Handle overnight shift: if shift_end <= shift_start, end is next day
        is_overnight = shift_end <= shift_start
        if is_overnight:
            shift_end_dt = datetime.combine(today + timedelta(days=1), shift_end)
        else:
            shift_end_dt = datetime.combine(today, shift_end)

        total_shift_hours = shift_end_dt - shift_start_dt
        diff = datetime.now() - existing_attendance.check_in
        if diff >= total_shift_hours:
            
            if self.noti_repo.last_sent_notifcation(
                emp.emp_id, diff, 'check_out'
            ):
                return
            
            if diff >= timedelta(hours = 10):
                formatted_diff = "10:00:00"
            else:
                formatted_diff = str(diff).split(".")[0]  # Get rid of microseconds for cleaner display
            # Send notification
            title = f"Shift Ended"
            body = f"Your shift ended, Working Hours {formatted_diff}. Please mark check-out."

            response = notifications(
                token=emp.fcm_token,
                title=title,
                body=body,
                devices_type=emp.device_type_id
            )

            # Log it
            try:
                self.noti_repo.insert_notification(
                    emp_id=emp.emp_id,
                    title=title,
                    body=body,
                    response=response[0]
                )       
            except Exception as e:
                print("Insertion Failed. Error Occurred: ",e)





    def _save_location_snapshot(self, user_id, location):
        pass

    async def _auto_check_attendance(self, user, location):
        pass
