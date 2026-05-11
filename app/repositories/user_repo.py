from app.models.user import User, EmpLogin, Employee, Department, CorporateLogin, HeadUsers
from app.models.shift_time import shift_time
from sqlalchemy import text

class UserRepository:

    def __init__(self, mssql_db, pg_db):
        self.mssql_db = mssql_db
        self.pg_db = pg_db

    def get_by_username(self, emp_id: int) -> User:
        return (
            self.mssql_db.query(User)
            .filter(User.emp_id == emp_id)
            .first()
        )
    
    def get_emp_corporate(self, emp_id: int):
        return(
            self.pg_db.query(CorporateLogin)
            .join(Employee, Employee.login_id == CorporateLogin.id)
            .filter(Employee.emp_id == emp_id).first()
        )
    
    def get_emp_by_id(self, emp_id: int) -> Employee:
        return (
            self.pg_db.query(Employee)
            .filter(Employee.emp_id == emp_id)
            .first()
        )
    
    def get_emp_by_contact(self, contact: str) -> Employee:
        return (
            self.pg_db.query(Employee)
            .filter(Employee.emp_contact == contact, Employee.status == 3)
            .first()
        )
    
    def get_active_user(self, id:int) -> EmpLogin:
        return (
            self.pg_db.query(EmpLogin)
            .filter(EmpLogin.emp_id == id, EmpLogin.is_active == True)
            .first()
        )
    
    def get_all_active_users(self,dept_ids:list, login_id:int):
        print(login_id)
        query = (
            self.pg_db.query(
                EmpLogin.u_id.label("u_id"),
                Employee.emp_id.label("emp_id"),
                Employee.emp_name.label("emp_name"),
                Department.dep_name.label("dep_name"),
                Employee.emp_station.label("emp_station"),
                Employee.emp_contact.label("emp_contact"),
                shift_time.shift_start.label("shift_start"),
                shift_time.shift_end.label("shift_end"),
                shift_time.assigned_shift.label("assigned_shift"),
                EmpLogin.device_type_id.label("device_type_id"),
                EmpLogin.last_login.label("last_login"),
                EmpLogin.fcm_token.label("fcm_token"),
                EmpLogin.is_active.label("is_active"),
                EmpLogin.last_reporting.label("last_reporting"),
                EmpLogin.app_version.label("app_version"),
                Employee.status.label("status")
            )
            .outerjoin(EmpLogin, Employee.emp_id == EmpLogin.emp_id)
            .outerjoin(Department, Employee.dept_id == Department.dep_id)
            .outerjoin(shift_time, Employee.emp_id == shift_time.emp_id)
            .filter(Employee.status == 3)
        )

        # 🚀 If dept_ids contains 10 or 7 → return all departments
        if dept_ids and 10 not in dept_ids and 7 not in dept_ids and 0 not in dept_ids:
            query = query.filter(Employee.dept_id.in_(dept_ids))
        if login_id != 1:
            query = query.filter(Employee.login_id == login_id)

        rows = query.all()
        return rows
        
    def get_logged_in_user(self):
        return(self.pg_db.query(EmpLogin)
               .join(Employee, Employee.emp_id==EmpLogin.emp_id)
               .filter(Employee.status == 3).all())
    
    def get_inactive_user(self, id:int) -> EmpLogin :
        return (
            self.pg_db.query(EmpLogin)
            # .filter(EmpLogin.login_id == id, EmpLogin.is_active == False) --wrong
            .first()
        )
    
    def upsert_login(self, data: dict) -> None:
        sql = text("""
            INSERT INTO public.employeesapplogin
                (user_id, device_id, fcm_token, last_login, creation_time,
                 app_version, os_version, brand, model, is_active,emp_code,devicestypeid)
            VALUES
                (:user_id, :device_id, :fcm_token, NOW(), NOW(),
                 :app_version, :os_version, :brand, :model, :is_active, :emp_id, :device_type_id)
            ON CONFLICT (emp_code)
            DO UPDATE SET
                device_id = EXCLUDED.device_id,
                fcm_token = EXCLUDED.fcm_token,
                last_login = NOW(),
                app_version = EXCLUDED.app_version,
                os_version = EXCLUDED.os_version,
                brand = EXCLUDED.brand,
                model = EXCLUDED.model,
                is_active = EXCLUDED.is_active,
                emp_code = EXCLUDED.emp_code,
                devicestypeid = EXCLUDED.devicestypeid
                   
        """)

        self.pg_db.execute(sql, data)
        self.pg_db.commit()

    def update_fcm_token(self, emp_id: int, fcm_token: str) -> None:
        emp = self.pg_db.query(EmpLogin).filter(EmpLogin.emp_id == emp_id).first()
        if emp:
            emp.fcm_token = fcm_token
            self.pg_db.commit()

    def logout_user(self, emp_id: int) -> None:
        # update is_active to False
        emp = self.pg_db.query(EmpLogin).filter(EmpLogin.emp_id == emp_id, EmpLogin.is_active == True).first()
        if emp:
            emp.is_active = False
            self.pg_db.commit()

    def get_corp(self, username:str, password:str):

        corp = (self.pg_db.query(CorporateLogin)
            .filter(CorporateLogin.username == username, CorporateLogin.password == password, CorporateLogin.is_active == True)
            .first())
        if corp:
            return True, "Corporate login successful", {"login_id": corp.id, "company_name": corp.company_name, "username": corp.username, "password": corp.password, "dept_id": None, "emp_id": None}
        else:
            result = (self.pg_db.query(HeadUsers, CorporateLogin.company_name).outerjoin(
                    CorporateLogin,
                    HeadUsers.login_id == CorporateLogin.id
                )
            .filter(HeadUsers.username == username, HeadUsers.password == password)
            .first())

            if result:
                head, company_name = result
                return True, "Head login successful", {"login_id": head.login_id, "company_name": company_name, "username": head.username, "password": head.password, "dept_id": head.dept_id, "emp_id": head.emp_id}
            else:
                return False, "User Not Found", None


    


    def update_app_version(self, emp_id: int, app_version: str) -> None:
        emp = self.pg_db.query(EmpLogin).filter(EmpLogin.emp_id == emp_id).first()
        if emp:
            emp.app_version = app_version
            self.pg_db.commit()   