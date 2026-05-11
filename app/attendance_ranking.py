import psycopg
from psycopg.rows import dict_row
from datetime import date, time, timedelta, datetime
import logging
import math
import os

# ----------------- Configuration -----------------
# Log file path (same folder as script)
LOG_FILE = os.path.join(os.path.dirname(__file__), "attendance_log_ranking.txt")

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    filemode='w',
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# Yesterday date
yesterday = date.today() - timedelta(days=1)

# ----------------- Functions -----------------
def get_public_holiday(connection, holiday_date):
    """Check if a given date is a public holiday."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM public.public_holidays WHERE date = %s LIMIT 1;",
                (holiday_date,)
            )
            result = cursor.fetchone()
            return result if result else None
    except Exception as e:
        logging.error(f"Error checking public holiday: {e}")
        return False

def is_on_leave(connection, emp_code, date):
    """Check if a given date is a Leave."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT is_on_leave(%s, %s);",
                (emp_code, date)
            )
            result = cursor.fetchone()
            return result['is_on_leave'] if result else False
    except Exception as e:
        logging.error(f"Error checking leave: {e}")
        return False



def calculate_lateness(check_in, shift_start, work_date):
    """Calculate late minutes and hours."""
    shift_start_dt = datetime.combine(work_date, shift_start)

    if not isinstance(check_in, datetime):
        check_in_dt = datetime.combine(work_date, check_in)
    else:
        check_in_dt = check_in

    if check_in_dt <= shift_start_dt:
        return 0, 0

    late_total_seconds = (check_in_dt - shift_start_dt).total_seconds()
    late_hours = int(late_total_seconds // 3600)
    late_minutes = int((late_total_seconds % 3600) // 60)

    logging.info(f"CHECK IN: {check_in_dt}, SHIFT START: {shift_start_dt}, LATE: {late_hours}h {late_minutes}m")
    return late_minutes, late_hours

def calculate_late_points(late_hours: int) -> int:
    """Calculate deduction points based on lateness hours."""
    if late_hours <= 0:
        return 0
    elif late_hours == 1:
        return -2
    elif late_hours == 2:
        return -3
    else:
        return -4

def get_employees_shift(connection, emp_code):
    """Get employee shift details from shift_schedule or shift_time."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM public.vw_employee_today_yesterday_shift where emp_code = %s and shift_day = 'YESTERDAY'",
                (emp_code,)
            )
            result = cursor.fetchone()
            if result:
                return {
                    "shift_start"   : result['shift_start'],
                    "shift_end"     : result['shift_end'],
                    "shift_type"     : result['shift_type'],
                }
            return None
    except Exception as e:
        logging.error(f"Error getting employee shift: {e}")
        return None


def get_employee_app_login_status(connection, emp_code):
    
    try:
        
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT is_active
                FROM public.employeesapplogin
                WHERE emp_code = %s
                """,
                (emp_code,)
            )

            result = cursor.fetchone()

            if result:
                return result['is_active']  # True or False directly

            return False  # No record found

    except Exception as e:
        logging.error(f"Error retrieving employee app login status: {e}")
        return False


def calculate_shift_hours(shift_start, shift_end):
    """Calculate total shift hours as a float."""
    start_dt = datetime.combine(date.today(), shift_start)
    end_dt   = datetime.combine(date.today(), shift_end)
    if end_dt < start_dt:           # overnight shift
        end_dt += timedelta(days=1)
    return (end_dt - start_dt).total_seconds() / 3600

def get_absent_deduction(shift_start, shift_end):
    """Full shift hours = absent deduction points (clamped to 10)."""
    shift_hours = calculate_shift_hours(shift_start, shift_end)
    deduction   = min(int(shift_hours), 10)
    return deduction, shift_hours



def save_deduction_reason(connection, attendance_id: int, reason_text: str):
    """Save attendance deduction reason — created_at handled by trigger."""
    try:
        with connection.cursor() as cur:
            cur.execute("""
                INSERT INTO public.attendance_deduction_reason (attendance_id, reason_text)
                VALUES (%s, %s)
                RETURNING deduction_id, attendance_id, reason_text, created_at;
            """, (attendance_id, reason_text))
            result = cur.fetchone()
            connection.commit()

            # print("save_deduction_reason")
            # logging.info(
            #     f"Saved deduction reason | "
            #     f"id: {result['deduction_id']} | "
            #     f"attendance_id: {result['attendance_id']} | "
            #     f"created_at: {result['created_at']} | "
            #     f"reason: {result['reason_text']}"
            # )
            return result
    except Exception as e:
        logging.error(f"Error saving deduction reason: {e}")
        return None

# ----------------- Database Connection -----------------
conn = psycopg.connect(
    host="192.168.20.186",
    port=5432,
    dbname="InternalCommunicationSystem",
    user="admin",
    password="admin123",
    row_factory=dict_row
)

with conn.cursor() as cur:
    try:
        # Fetch active employees with shift
        employee_query = """
            SELECT
                e.emp_code,
                e.emp_name,
                es.shift_start,
                es.shift_end,
                e.dept_id
            FROM public.employee e
            INNER JOIN public.shift_time es
                ON e.emp_code = es.employee_id
            WHERE e.status = 3
            ORDER BY e.emp_id ASC;
        """
        cur.execute(employee_query)
        employees = cur.fetchall()
        index=0
        for emp in employees:
            emp_code = emp["emp_code"]
            emp_name = emp["emp_name"]
            # shift_start = emp["shift_start"]
            # shift_end = emp["shift_end"]

            result = get_employee_app_login_status(conn, emp_code)
            if result==False:
                continue

           
            # print(is_on_leave(conn , emp_code,yesterday))
            data = get_employees_shift(conn, emp_code)
           

            # Check yesterday attendance
            attendance_query = """
                SELECT
                    id as attendance_id,
                    emp_code,
                    date,
                    check_in,
                    check_out,
                    working_hours,
                    status,
                    points
                FROM public.attendance
                WHERE emp_code = %s AND date = %s
                LIMIT 1;
            """
            cur.execute(attendance_query, (emp_code, yesterday))
            attendance = cur.fetchone()
            sunday = yesterday.weekday() == 6
            saturday = yesterday.weekday() == 5
            friday = yesterday.weekday() == 4
            # Attendance NOT found → INSERT
            if not attendance:

                if not data:
                    continue
                
                public_holiday = get_public_holiday(conn, yesterday)
                if public_holiday:
                    emp_status = "Public Holiday"
                    reason_text = f"Public Holiday '{public_holiday['name']}' on {yesterday} — no point deduction. Points: 0"
                    shift_time = f"00:00 - 00:00"
                elif data['shift_type']=="OFF DAY":
                    emp_status = "Off Day"
                    reason_text = f"Off Day ({yesterday}) — no point deduction. Points: 0"
                    shift_time = f"00:00 - 00:00"
                elif sunday:
                    emp_status = "Off Day"
                    reason_text = f"Off Day (Sunday {yesterday}) — no point deduction. Points: 0"
                    shift_time = f"00:00 - 00:00"
                elif is_on_leave(conn , emp_code,yesterday):
                    emp_status = "Leave"
                    reason_text = f"Leave recorded on {yesterday} — no point deduction. Points: 0"
                    shift_time = f"00:00 - 00:00"
                else:


                    shift_start = data.get("shift_start")
                    shift_end = data.get("shift_end")

                    # skip if both are None
                    if shift_start is None and shift_end is None:
                        continue

                    emp["shift_start"] = shift_start
                    emp["shift_end"] = shift_end

                    shift_start = emp["shift_start"]
                    shift_end = emp["shift_end"]
                    
                    shift_time = f"{shift_start.strftime('%H:%M')} - {shift_end.strftime('%H:%M')}"
                    working_hours_point = calculate_shift_hours(shift_start, shift_end)
                    logging.info(f"Processing employee: {emp_code} - {emp_name}")
                    emp_status = "Absent"
                    deduction_pts, shift_hours = get_absent_deduction(
                        emp["shift_start"], emp["shift_end"]
                    )


                    absent_points    = deduction_pts
                    reason_text = f"Absent on {yesterday} — shift {shift_time} = {shift_hours:.1f} hrs → full shift deducted. Points: {absent_points}"


                insert_query = """
                    INSERT INTO public.attendance (
                        emp_code, date, status, working_hours, is_manual_in , is_manual_out, points,shift
                    )
                    VALUES (%s, %s, %s, %s, FALSE , FALSE , 0, %s)
                    RETURNING *;
                """
                cur.execute(insert_query, (emp_code, yesterday, emp_status, "00:00:00",str(shift_time)))
                attendance = cur.fetchone()
                conn.commit()
                attendance_id = attendance["id"]
                save_deduction_reason(conn, attendance_id, reason_text)
                logging.info(f"Inserted attendance for {emp_code} as {emp_status} | attendance_id: {attendance_id}")


                logging.info(f"Inserted attendance for {emp_code} as {emp_status}")

            # Attendance FOUND but checkout is NULL → AUTO CLOSE
            elif attendance and attendance["check_in"] and attendance["check_out"] is None:
                
                if not data:
                    continue

                shift_start = data.get("shift_start")
                shift_end = data.get("shift_end")

                # skip if both are None
                if shift_start is None and shift_end is None:
                    continue

                emp["shift_start"] = shift_start
                emp["shift_end"] = shift_end

                shift_start = emp["shift_start"]
                shift_end = emp["shift_end"]
                
                shift_time = f"{shift_start.strftime('%H:%M')} - {shift_end.strftime('%H:%M')}"
                working_hours_point = calculate_shift_hours(shift_start, shift_end)
                logging.info(f"Processing employee: {emp_code} - {emp_name}")




                late_minutes, late_hours = calculate_lateness(attendance["check_in"], emp["shift_start"], yesterday)
                deduction_points = calculate_late_points(late_hours)
                deduction_points = deduction_points - 2
                
                check_in_dt = attendance["check_in"]
                if not isinstance(check_in_dt, datetime):
                    check_in_dt = datetime.combine(yesterday, check_in_dt)

                shift_end_dt = datetime.combine(yesterday, emp["shift_end"])
                shift_end_note=""
                if emp["dept_id"] != 3 and  emp["dept_id"] != 14: 
                    if saturday:
                        shift_end_dt = datetime.combine(yesterday, time(13,0,0))
                    else: 
                        if check_in_dt > shift_end_dt:
                            # working_hours = timedelta(hours=5)
                            # check-in after shift end → only 5 hours credited
                            shift_end_dt = check_in_dt + timedelta(hours=5)
                            shift_end_note = f"Check-in after shift end → only 5 hrs credited. Auto-closed at {shift_end_dt.strftime('%H:%M')}."
                        else:
                            if shift_end_dt < check_in_dt:
                                shift_end_dt += timedelta(days=1)   # overnight shift
                            # working_hours = shift_end_dt - check_in_dt
                
                else:
                    if check_in_dt > shift_end_dt:
                        # working_hours = timedelta(hours=5)
                        # check-in after shift end → only 5 hours credited
                        shift_end_dt = check_in_dt + timedelta(hours=5)
                        shift_end_note = f"Check-in after shift end → only 5 hrs credited. Auto-closed at {shift_end_dt.strftime('%H:%M')}."
                    else:
                        if shift_end_dt < check_in_dt:
                            shift_end_dt += timedelta(days=1)   # overnight shift
                        # working_hours = shift_end_dt - check_in_dt

                working_hours = shift_end_dt - check_in_dt

                update_query = """
                    UPDATE public.attendance
                    SET  working_hours = %s,is_manual_out=False
                    WHERE emp_code = %s AND date = %s
                    RETURNING *;
                """
                cur.execute(update_query, (str(working_hours), emp_code, yesterday))
                attendance = cur.fetchone()
                conn.commit()

                       
                worked_hours_total = working_hours
                if isinstance(worked_hours_total, str):
                    h, m, s = map(int, worked_hours_total.split(":"))
                    worked_hours_total = timedelta(hours=h, minutes=m, seconds=s)
                worked_hours_in_hours = worked_hours_total.total_seconds() / 3600

                # Final deduction
                grace = 10/60
                worked_pts      = math.floor(worked_hours_in_hours + grace)
                final_deduction = deduction_points + math.floor(worked_hours_in_hours + grace)
                cap_note = ""
                if final_deduction >= 10:
                    final_deduction = 10
                    cap_note        = " (capped at max 10)"
                elif final_deduction <= 0:
                    final_deduction = 0
                    cap_note        = " (floored at 0)"
                else:
                    cap_note        = ""



                # ── Build reason text ──────────────────────────────────────────────
                if late_hours == 0:
                    late_reason = "On time — no late deduction."
                elif late_hours == 1:
                    late_reason = f"Late {late_hours}h {late_minutes}m → deduction: -2 pts (1 hour late)."
                elif late_hours == 2:
                    late_reason = f"Late {late_hours}h {late_minutes}m → deduction: -3 pts (2 hours late)."
                else:
                    late_reason = f"Late {late_hours}h {late_minutes}m → deduction: -4 pts (3+ hours late, max penalty locked)."

                reason_text = (
                    f"[Auto-checkout] No check-out recorded → -2 pts penalty. "
                    f"{late_reason} "
                    f"{shift_end_note} "                               # ← shift log here
                    f"Auto-closed at {shift_end_dt.strftime('%H:%M')}. "
                    f"Worked {worked_hours_in_hours:.2f} hrs (+{worked_pts} pts). "
                    f"Final points: {final_deduction} {cap_note}."
                )
               

                # Update points in table
                update_points_query = """
                    UPDATE public.attendance
                    SET points = %s
                    WHERE emp_code = %s AND date = %s
                """
                cur.execute(update_points_query, (final_deduction, emp_code, yesterday))
                conn.commit()
                logging.info(f"Auto-checked out {emp_code} at {shift_end_dt}, working hours: {working_hours}")

            # Calculate lateness
            elif attendance["check_in"]:



                 
                if not data:
                    continue

                shift_start = data.get("shift_start")
                shift_end = data.get("shift_end")

                # skip if both are None
                if shift_start is None and shift_end is None:
                    continue

                emp["shift_start"] = shift_start
                emp["shift_end"] = shift_end

                shift_start = emp["shift_start"]
                shift_end = emp["shift_end"]
                
                shift_time = f"{shift_start.strftime('%H:%M')} - {shift_end.strftime('%H:%M')}"
                working_hours_point = calculate_shift_hours(shift_start, shift_end)
                logging.info(f"Processing employee: {emp_code} - {emp_name}")



                
                
                late_minutes, late_hours = calculate_lateness(attendance["check_in"], emp["shift_start"], yesterday)
                deduction_points = calculate_late_points(late_hours)

                # Convert working_hours to hours
                worked_hours_total = attendance["working_hours"]
                if isinstance(worked_hours_total, str):
                    h, m, s = map(int, worked_hours_total.split(":"))
                    worked_hours_total = timedelta(hours=h, minutes=m, seconds=s)
                worked_hours_in_hours = worked_hours_total.total_seconds() / 3600

                # Final deduction
                grace = 10/60
                worked_pts      = math.floor(worked_hours_in_hours + grace)
                final_deduction = deduction_points + math.floor(worked_hours_in_hours + grace)
                 
                # ── Clamp ─────────────────────────────────────────────────────────
                cap_note = ""
                if final_deduction >= 10:
                    final_deduction = 10
                    cap_note        = " (capped at max 10)"
                elif final_deduction <= 0:
                    final_deduction = 0
                    cap_note        = " (floored at 0)"
                else:
                    cap_note        = ""

                # Update points in table
                update_points_query = """
                    UPDATE public.attendance
                    SET points = %s
                    WHERE emp_code = %s AND date = %s
                """
                cur.execute(update_points_query, (final_deduction, emp_code, yesterday))
                conn.commit()


                
                # ── Build reason text ──────────────────────────────────────────────
                if late_hours == 0:
                    late_reason = "On time — no late deduction."
                elif late_hours == 1:
                    late_reason = f"Late {late_hours}h {late_minutes}m → deduction: -2 pts (1 hour late)."
                elif late_hours == 2:
                    late_reason = f"Late {late_hours}h {late_minutes}m → deduction: -3 pts (2 hours late)."
                else:
                    late_reason = f"Late {late_hours}h {late_minutes}m → deduction: -4 pts (3+ hours late, max penalty locked)."
                
                
                reason_text = (
                        f"{late_reason} "
                        f"Worked {worked_hours_in_hours:.2f} hrs (+{worked_pts} pts). "
                        f"Final points: {final_deduction} {cap_note}."
                    )

                # ── Save reason ────────────────────────────────────────────────────
                save_deduction_reason(conn, attendance["attendance_id"], reason_text)
                logging.info(f"Updated points for {emp_code}: {final_deduction}")

            # Display result
            logging.info(f"Attendance: {attendance}")

    except Exception as e:
        logging.exception(f"Error processing attendance: {e}")

conn.close()
logging.info("Attendance processing completed.")
