from urllib import response
from app.repositories.user_repo import UserRepository
from app.repositories.otp_repo import OTPRepository, MessageRepository
from app.repositories.attendance_repo import AttendanceRepository
from app.utils.functions import generate_numeric_otp
from sqlalchemy.orm import Session
from datetime import datetime, timedelta




class AuthService:

    def __init__(self,mssql_db: Session, pg_db: Session):
        self.user_repo = UserRepository(mssql_db, pg_db)
        self.otp_repo = OTPRepository(mssql_db, pg_db)
        self.message_repo = MessageRepository(mssql_db, pg_db)
        self.attendance_repo = AttendanceRepository(mssql_db, pg_db)


    def login(self, username: str, contact: str, deviceid: int):

        # Get employee by contact
        emp = self.user_repo.get_emp_by_contact(contact)

        if not emp:
            return False, "Invalid contact", None
        
        corporate = self.user_repo.get_emp_corporate(emp.emp_id)

        TEST_USERS = {
            "03403933851": 707070,
            "03252849282": 707070,
        }
        
        # TEST_CONTACT = "03403933851"
        # TEST_OTP = 707070


        if contact in TEST_USERS:
            otp = TEST_USERS[contact]
        else:
            otp = generate_numeric_otp(6)

            # Check if already logged in
            is_active = self.user_repo.get_active_user(emp.emp_id)
            if is_active:
                return False, "You are already logged in. Please contact the HR department.", None
            

        # Send OTP
        response = self.send_otp(
            device_id=deviceid,
            contact=emp.emp_contact,
            otp=otp
        )

        if not response:
            return False, "Failed to send OTP. Please try again.", None

        # Get user record
        user = self.user_repo.get_by_username(emp.emp_id)
        u_id = user.id if user else None

        # Success response
        return True, "Employee Verified", {
            "employee_id": str(emp.emp_id),
            # "employee_station": corporate.company_name if not emp.emp_station else f"{corporate.company_name} ({emp.emp_station})",
            "employee_station":emp.emp_station,
            "employee_name": emp.emp_name,
            "u_id": str(u_id) if u_id else "",
        }

    def send_otp(self, device_id: str, contact: int, otp: str):
        
        try:
            # Create OTP in PostgreSQL
            message = f"""Your OTP for registering on iTecknologi Smart app is {otp}. Do not share this password with anyone. If this is not you, contact us at +9221111148325"""

            self.message_repo.create(sms=message, number=str(contact), scheduled_date=datetime.now())
            # self.message_repo.create_otp_log(sms=message, number=str(contact))
            self.otp_repo.create(device_id=device_id, otp=otp, expires_at=datetime.now() + timedelta(minutes=5))

            return True
        except Exception as e:
            print(f"Error sending OTP: {e}")
            return False

    def verify_otp(self, u_id: int, device_id: str, otp: str, fcm_token: str = None, app_version: str = None,
                   os_version: str = None, brand: str = None, model: str = None, emp_id: int = None, device_type_id: int = None):
        
        get_valid_otp = self.otp_repo.get_valid(device_id, otp)

        if not get_valid_otp:
            return False, "Invalid or expired OTP"
        
        # is_active = self.user_repo.get_active_user(emp_id)
        # if is_active:
        #     return False, "You are already logged in, Please contact the HR department."
        # else:
        self.user_repo.upsert_login({
            "user_id": u_id,
            "device_id": device_id,
            "fcm_token": fcm_token,
            "app_version": app_version,
            "os_version": os_version,
            "brand": brand,
            "model": model,
            "emp_id": emp_id,
            "is_active": True,
            "device_type_id": device_type_id
        })

        return True, "OTP verified successfully"

    def is_active(self, u_id: int, emp_id: int, app_version: str = None):
        is_active = self.user_repo.get_active_user(emp_id)
        blacklisted = self.attendance_repo.get_blacklisted(emp_id)

        if app_version:
            self.user_repo.update_app_version(emp_id, app_version)
        if is_active and not blacklisted:
            return True, "User is active"
        elif blacklisted:
            return False, "User is blacklisted"
        else:
            return False, "User is not active"
    
    def get_all_active_users(self,dept_ids:list, login_id:int):
        try:
            rows = self.user_repo.get_all_active_users(dept_ids,login_id)
            data = {
                row.emp_id: {
                    **row._mapping,
                    "fcm_token": "fcm generated" if row.fcm_token and len(row.fcm_token) >= 32 else "fcm not generated",
    
                }
                for row in rows
            }
            return True, "Active users retrieved successfully", data
        except Exception as e:
            print(f"Error retrieving active users: {e}")
            return False, "Error retrieving active users", None

    def logout(self, u_id: int, emp_id: int):
        try:
            self.user_repo.logout_user(emp_id)
            blacklisted = self.attendance_repo.get_blacklisted(emp_id)
            if blacklisted:
                success, message =self.attendance_repo.remove_blacklisted(emp_id)
                if not success:
                    return False, "Error removing from blacklist"

            return True, "User logged out successfully"
        except Exception as e:
            print(f"Error logging out user: {e}")
            return False, "Error logging out user"
        
    def corp_login(self, username:str, password:str):
        return (self.user_repo.get_corp(username,password))
        if corp:
            return True, "Corporate login successful", {"login_id": corp.id, "company_name": corp.company_name, "username": corp.username, "password": corp.password}
        else:
            return False, "Invalid corporate credentials", None
