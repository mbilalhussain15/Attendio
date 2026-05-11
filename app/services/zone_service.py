from sqlalchemy.orm import Session
from datetime import datetime, timedelta, date, time
from app.repositories.zone_repo import ZoneRepository


import json
from decimal import Decimal


class ZoneService:

    def __init__(self,mssql_db: Session, pg_db: Session):
        self.zone_repo = ZoneRepository(mssql_db, pg_db)

    def get_zones(self, login_id: int):
        zones =  self.zone_repo.get_zones(login_id)
        if zones is not None:
            return True, "Zones retrieved successfully", zones
        else:
                return False, "No zones found for the given login_id", None
        
    def add_zone(self, officename: str, polygon: list, loginid: int):
        return self.zone_repo.add_zone(officename, polygon, loginid)
    
    def edit_zone(self,zone_id, officename: str, polygon: list, loginid: int):
        return self.zone_repo.edit_zone(zone_id, officename, polygon, loginid)
    
    def delete_zone(self, zone_id: int):
        return self.zone_repo.delete_zone(zone_id)