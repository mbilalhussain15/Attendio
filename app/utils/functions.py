import random
import json
import token
import requests
import google.auth.transport.requests
import google.oauth2.service_account
from datetime import datetime, time

def parse_shift_time(shift_string: str) -> tuple:
    
    try:
        if not shift_string or '-' not in shift_string:
            return None, None
        
        # Split by dash and strip whitespace
        parts = shift_string.split('-')
        if len(parts) != 2:
            return None, None
        
        start_str = parts[0].strip()
        end_str = parts[1].strip()
        
        # Parse start time
        start_time = datetime.strptime(start_str, '%H:%M:%S').time() if len(start_str.split(':')) == 3 else datetime.strptime(start_str, '%H:%M').time()
        
        # Parse end time
        end_time = datetime.strptime(end_str, '%H:%M:%S').time() if len(end_str.split(':')) == 3 else datetime.strptime(end_str, '%H:%M').time()
        
        return start_time, end_time
        
    except (ValueError, AttributeError) as e:
        print(f"Error parsing shift time '{shift_string}': {e}")
        return None, None

def generate_numeric_otp(n):
    generator = "1357902468"
    result = ""
    for _ in range(n):
        result += random.choice(generator)
    return result



def is_point_in_polygon_already_in(lon: float, lat: float, polygon: list) -> bool:
    """
    polygon: list of [lon, lat]
    """
    inside = False
    n = len(polygon)

    x, y = lon, lat

    p1x, p1y = polygon[0]
    for i in range(n + 1):
        p2x, p2y = polygon[i % n]

        if y > min(p1y, p2y):
            if y <= max(p1y, p2y):
                if x <= max(p1x, p2x):
                    if p1y != p2y:
                        xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                    if p1x == p2x or x <= xinters:
                        inside = not inside

        p1x, p1y = p2x, p2y

    return inside

import math

def is_point_in_polygon_old(lon: float, lat: float, polygon: list, buffer_meters=60) -> bool:
    """
    polygon: list of [lon, lat]
    buffer_meters: how close to polygon counts as "inside" (meters)
    """
    # Convert meters to approximate degrees
    buffer_lat = buffer_meters * 0.000009  # ~1 meter in degrees latitude

    def meters_to_lon_deg(meters, lat):
        return meters * 0.000009 / math.cos(math.radians(lat))

    buffer_lon = meters_to_lon_deg(buffer_meters, lat)

    # First, check if point is inside polygon
    if is_point_in_polygon_already_in(lon, lat, polygon):
        return True

    # Otherwise, check if point is close to any edge
    n = len(polygon)
    for i in range(n):
        x1, y1 = polygon[i]
        x2, y2 = polygon[(i + 1) % n]

        # Point-line distance formula in degrees
        px, py = lon, lat
        dx = x2 - x1
        dy = y2 - y1
        if dx == 0 and dy == 0:
            # Edge is a point
            dist = math.hypot(px - x1, py - y1)
        else:
            t = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
            closest_x = x1 + t * dx
            closest_y = y1 + t * dy
            dist = math.hypot(px - closest_x, py - closest_y)

        # Convert degree distance to meters roughly
        if dist <= max(buffer_lat, buffer_lon):
            return True

    return False

def is_point_in_polygon(lon: float, lat: float, polygon: list, buffer_meters=60) -> bool:
    LAT_M = 111_320  # meters per degree latitude

    def deg_dist_to_meters(dlon, dlat, ref_lat):
        mx = dlon * LAT_M * math.cos(math.radians(ref_lat))
        my = dlat * LAT_M
        return math.hypot(mx, my)

    if is_point_in_polygon_already_in(lon, lat, polygon):
        return True

    n = len(polygon)
    for i in range(n):
        x1, y1 = polygon[i]       # lon, lat
        x2, y2 = polygon[(i + 1) % n]

        px, py = lon, lat
        dx, dy = x2 - x1, y2 - y1

        if dx == 0 and dy == 0:
            dist_deg_lon = px - x1
            dist_deg_lat = py - y1
        else:
            t = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
            closest_x = x1 + t * dx
            closest_y = y1 + t * dy
            dist_deg_lon = px - closest_x
            dist_deg_lat = py - closest_y

        dist_m = deg_dist_to_meters(dist_deg_lon, dist_deg_lat, lat)

        if dist_m <= buffer_meters:  # ✅ now comparing meters to meters
            return True

    return False


def format_timedelta(td):
    if not td:
        return "-"
    total_seconds = int(td.total_seconds())
    hours, remainder = divmod(total_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02}"

def format_timedelta_h_m(td):
    """Format timedelta to '12h 40m' or '23m 43s' or '45s' style."""

    if isinstance(td, str):
        # handle '5:57:46.108908' format
        td = td.split('.')[0]        # strip microseconds → '5:57:46'
        h, m, s = map(int, td.split(':'))
        total_seconds = h * 3600 + m * 60 + s
    else:
        total_seconds = int(td.total_seconds())
    # total_seconds = int(td.total_seconds())
    hours         = total_seconds // 3600
    minutes       = (total_seconds % 3600) // 60
    seconds       = total_seconds % 60

    if hours > 0:
        return f"{hours}h {minutes}m"
    elif minutes > 0:
        return f"{minutes}m {seconds}s"
    else:
        return f"{seconds}s"
        
def notifications(token: str, title: str, body: str, data: dict = None,devices_type=1):

    try:
        scopes = ["https://www.googleapis.com/auth/firebase.messaging"]
        service_account_key = "service-account.json"

        credentials = google.oauth2.service_account.Credentials.from_service_account_file(service_account_key, scopes=scopes)
        auth_request = google.auth.transport.requests.Request()
        credentials.refresh(auth_request)
        access_token = credentials.token

        # Construct the request URL
        project_id = 'internalcommuncationsystem'
        url = f'https://fcm.googleapis.com/v1/projects/{project_id}/messages:send'
        
       
        if data is None:
            data = {}

        if devices_type ==1:  # For Android
            message = {
                "message": {
                    "token": token,
                    "android": {
                        "priority": "high"
                    },
                    "data": {
                        "title": title.strip(),
                        "body": body.strip(),
                    }
                }
            }
        else:   # For IOS
            message = {
                            "message": {
                                "token": token,
                                "notification": {
                                    "title": title.strip(),
                                    "body": body.strip()
                                },
                                "data": {
                                    **data
                                },
                                "apns": {
                                    "headers": {
                                        "apns-priority": "10"
                                    },
                                    "payload": {
                                        "aps": {
                                            "alert": {
                                                "title": title.strip(),
                                                "body": body.strip()
                                            },
                                            "sound": "default",
                                            "badge": 1,
                                            "content-available": 1
                                        }
                                    }
                                }
                            }
                        }

        import json
        payload_str = json.dumps(message, indent=2)
        # print(f"=== PYTHON BACKEND PAYLOAD ===")
        # print(payload_str)
        # print(f"================================")

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {access_token}",
        }

        response = requests.post(url, headers=headers, json=message,timeout=10)
        resp = 'Invalid FCM'
        if response.status_code == 200:
            json_resp = response.json()
            if 'name' in json_resp:
                full_message_id = json_resp['name']
                # Extract the actual message ID part
                message_id = full_message_id.split('/')[-1]
                # return {"status": "Success", "message_id": message_id}
                return response.status_code,message_id
            else:
                return 500,response.text
            
            
        return 500, response.text
    except Exception as e:
        print(f"Error sending notification: {e}")
        return 500, "Invalid FCM: "+str(e)
    
def Geolocation(lat, lng):
    try:
        url = f"http://192.168.20.244:777/geopoint?lat={lat}&lng={lng}"
        r = requests.get(url, timeout=5)
        if r.status_code == 200 and r.json().get("success"):
            return r.json().get("location", "Unknown")
    except Exception:
        pass
    return "N/A"