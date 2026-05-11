from app.models.zone import Zones
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime, date, timedelta
from decimal import Decimal
from sqlalchemy.dialects.postgresql import insert
import json


class ZoneRepository:

    def __init__(self, mssql_db, pg_db):
        self.mssql_db = mssql_db
        self.pg_db = pg_db

    def get_zones(self, login_id: int):
        try:
            if login_id ==1:
                zones = self.pg_db.query(Zones).all()
            else:
                zones = self.pg_db.query(Zones).filter(Zones.login_id == login_id).all()
            # create a dictionary to hold the zones data
            zones_data = {}
            for zone in zones:
                zones_data[zone.zone_id] = {
                    "office_name": zone.office_name,
                    "polygon": zone.polygon
                }
            return zones_data

        except SQLAlchemyError as e:
            return None
        
    def add_zone(self, officename: str, polygon: list, loginid: int):
        try:
            # check if polygon is an empty list
            if not polygon:
                return False, "Polygon cannot be empty", {}
            # Convert polygon list to string for storage
            polygon_str = json.dumps(polygon)
            zone = Zones(
                office_name=officename,
                polygon=polygon_str,
                login_id=loginid
            )
            self.pg_db.add(zone)
            self.pg_db.commit()
            self.pg_db.refresh(zone)
            return True, "Zone added successfully", {"zone_id": zone.zone_id}
        except SQLAlchemyError as e:
            self.pg_db.rollback()
            return False, f"Error adding zone: {str(e)}", {}
        
    def edit_zone(self,zone_id, officename: str, polygon: list, loginid: int):
        try:
            zone = self.pg_db.query(Zones).filter(Zones.zone_id == zone_id).first()
            if not zone:
                return False, "Zone not found", {}
            # check if polygon is an empty list
            if not polygon:
                return False, "Polygon cannot be empty", {}
            # Convert polygon list to string for storage
            polygon_str = json.dumps(polygon)
            zone.office_name = officename
            zone.polygon = polygon_str
            zone.login_id = loginid
            self.pg_db.commit()
            return True, "Zone updated successfully", {"zone_id": zone.zone_id}
        except SQLAlchemyError as e:
            self.pg_db.rollback()
            return False, f"Error updating zone: {str(e)}", {}
        
    def delete_zone(self, zone_id: int):
        try:
            zone = self.pg_db.query(Zones).filter(Zones.zone_id == zone_id).first()
            if not zone:
                return False, "Zone not found", {}
            self.pg_db.delete(zone)
            self.pg_db.commit()
            return True, "Zone deleted successfully", {}
        except SQLAlchemyError as e:
            self.pg_db.rollback()
            return False, f"Error deleting zone: {str(e)}", {}
        