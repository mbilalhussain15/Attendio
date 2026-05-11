from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Date
from app.db.postgres import Base_pg
from app.db.sqlserver import Base_sql


class Zones(Base_pg):
     __tablename__ = 'officezone'

     zone_id = Column("officezoneid", Integer, primary_key=True)
     office_name = Column("officename", String, nullable=False)
     polygon = Column("polygon", String, nullable=False)
     login_id = Column("loginid", Integer, nullable=False)