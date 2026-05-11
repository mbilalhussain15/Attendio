from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, ARRAY
from app.db.postgres import Base_pg
from app.db.sqlserver import Base_sql


# /****** Script for SelectTopNRows command from SSMS  ******/
# SELECT TOP (1000) [U_ID]
#       ,[U_NAME]
#       ,[PASS]
#       ,[UL_ID]
#       ,[CREATION_DATE]
#       ,[CREATED_BY]
#       ,[MODIFICATION_DATE]
#       ,[MODIFIED_BY]
#       ,[REGIONS]
#       ,[RIGHTS]
#       ,[USER_TYPE]
#       ,[EMAIL]
#       ,[IS_ACTIVE]
#       ,[EMPLOYEE_ID]
#       ,[REPORTS_TO_EMP_ID]
#       ,[HEAD_EMP_ID]
#       ,[HR_Dept_Id]
#   FROM [ERP_Tracking].[dbo].[USERS]



class User(Base_sql):
    __tablename__ = "USERS"

    id = Column("U_ID", Integer, primary_key=True)
    emp_id = Column("EMPLOYEE_ID", Integer, nullable=False)
    username = Column("U_NAME", String, nullable=False)
    password = Column("PASS", String, nullable=False)
    is_active = Column("IS_ACTIVE", Boolean, default=True)


class EmpLogin(Base_pg):
    __tablename__ = "employeesapplogin"

    # SELECT login_id, user_id, device_id, fcm_token, last_login, last_reporting, creation_time, app_version, os_version, brand, model, is_active, x, y
	# FROM public.employeesapplogin;

    login_id = Column("login_id", Integer, primary_key=True)
    u_id = Column("user_id", Integer, nullable=False)
    device_id = Column("device_id", String, nullable=True)  
    is_active = Column("is_active", Boolean, default=True)
    fcm_token  = Column("fcm_token", String, nullable=True)
    last_login = Column("last_login", DateTime, nullable=True)
    last_reporting = Column("last_reporting", DateTime, nullable=True)    
    creation_time = Column("creation_time", DateTime, nullable=True)
    app_version = Column("app_version", String, nullable=True)
    os_version = Column("os_version", String, nullable=True)
    brand = Column("brand", String, nullable=True)
    model = Column("model", String, nullable=True)
    x = Column("x", Float, nullable=True)
    y = Column("y", Float, nullable=True)
    emp_id = Column("emp_code", Integer, nullable=False)
    device_type_id = Column("devicestypeid", Integer, nullable=True)


class Employee(Base_pg):

    __tablename__ = "employee"

    id = Column("emp_id", Integer, primary_key=True)
    emp_name = Column("emp_name", String, nullable=False)
    emp_contact = Column("emp_contact", String, nullable=True)
    emp_id = Column("emp_code", Integer, nullable=True)
    emp_station = Column("emp_station", String, nullable=True)
    dept_id = Column("dept_id", Integer, nullable=True)
    status = Column("status", Integer, nullable=True)  # Assuming 3 is the default status for active employees
    emp_cnic = Column("emp_cnic", String, nullable=True)
    login_id = Column("loginid", Integer, nullable=True)
    zone_id = Column("zoneid", Integer, nullable=True)


class Department(Base_pg):

    __tablename__ = "department"

    dep_id = Column("dept_id", Integer, primary_key=True)
    dep_name = Column("dept_name", String, nullable=False)
    login_id = Column("loginid", Integer, nullable=True)

class CorporateLogin(Base_pg):

    __tablename__ = "ICS_login"

    id = Column("loginid", Integer, primary_key=True)
    company_name = Column("company_name", String, primary_key=True)
    username = Column("username", String, primary_key=True)
    password = Column("password", String, primary_key=True)
    is_active = Column("is_active", Boolean, primary_key=True)
    created_at = Column("created_at", Integer, primary_key=True)
    updated_at = Column("updated_at", Integer, primary_key=True)


class HeadUsers(Base_pg):

    __tablename__ = "head_users"

    id = Column("id", Integer, primary_key=True)
    username = Column("username", String, primary_key=True)
    password = Column("password", String, primary_key=True)
    emp_id = Column("emp_code", Integer, primary_key=True)
    dept_id = Column("dept_id", ARRAY(Integer))
    login_id = Column("loginid", Integer, primary_key=True)

    
    
     