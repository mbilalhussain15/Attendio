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
                "SELECT 1 FROM public.public_holidays WHERE date = %s LIMIT 1;",
                (holiday_date,)
            )
            return cursor.fetchone() is not None
    except Exception as e:
        logging.error(f"Error checking public holiday: {e}")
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
                "SELECT * FROM get_employee_shift(%s::varchar);",
                (str(emp_code),)
            )
            result = cursor.fetchone()
            if result:
                return {
                    "shift_start"   : result['shift_start'],
                    "shift_end"     : result['shift_end'],
                }
            return None
    except Exception as e:
        logging.error(f"Error getting employee shift: {e}")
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
            WHERE e.status = 3  and isapp = 1
            ORDER BY e.emp_id ASC;
        """
        cur.execute(employee_query)
        employees = cur.fetchall()

        for emp in employees:
            emp_code = emp["emp_code"]
            emp_name = emp["emp_name"]
            # shift_start = emp["shift_start"]
            # shift_end = emp["shift_end"]

            data = get_employees_shift(conn, emp_code)

            if data:
                emp["shift_start"]   = data["shift_start"]
                emp["shift_end"]     = data["shift_end"]

            shift_start = emp["shift_start"]
            shift_end = emp["shift_end"]

            
            shift_time = f"{shift_start.strftime('%H:%M')} - {shift_end.strftime('%H:%M')}"



            logging.info(f"Processing employee: {emp_code} - {emp_name}")

            # Check yesterday attendance
            attendance_query = """
                SELECT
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
                if get_public_holiday(conn, yesterday):
                    emp_status = "Public Holiday"
                elif sunday:
                    emp_status = "Off Day"
                else:
                    emp_status = "Absent"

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
                logging.info(f"Inserted attendance for {emp_code} as {emp_status}")

            # Attendance FOUND but checkout is NULL → AUTO CLOSE
            elif attendance and attendance["check_in"] and attendance["check_out"] is None:
                
                late_minutes, late_hours = calculate_lateness(attendance["check_in"], emp["shift_start"], yesterday)
                deduction_points = calculate_late_points(late_hours)
                deduction_points = deduction_points - 2
                
                check_in_dt = attendance["check_in"]
                if not isinstance(check_in_dt, datetime):
                    check_in_dt = datetime.combine(yesterday, check_in_dt)

                shift_end_dt = datetime.combine(yesterday, emp["shift_end"])

                if emp["dept_id"] != 3 and  emp["dept_id"] != 14: 
                    if saturday:
                        shift_end_dt = datetime.combine(yesterday, time(13,0,0))
                    else: 
                        if check_in_dt > shift_end_dt:
                            # working_hours = timedelta(hours=5)
                            shift_end_dt = check_in_dt + timedelta(hours=5)
                        else:
                            if shift_end_dt < check_in_dt:
                                shift_end_dt += timedelta(days=1)
                            # working_hours = shift_end_dt - check_in_dt
                
                else:
                    if check_in_dt > shift_end_dt:
                        # working_hours = timedelta(hours=5)
                        shift_end_dt = check_in_dt + timedelta(hours=5)
                    else:
                        if shift_end_dt < check_in_dt:
                            shift_end_dt += timedelta(days=1)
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
                final_deduction = deduction_points + math.floor(worked_hours_in_hours + grace)
                if final_deduction > 10:
                    final_deduction = 10
                
                if final_deduction < 0:
                    final_deduction = 0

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
                late_minutes, late_hours = calculate_lateness(attendance["check_in"], emp["shift_start"], yesterday)
                deduction_points = calculate_late_points(late_hours)

                # Convert working_hours to hours
                worked_hours_total = attendance["working_hours"]
                if isinstance(worked_hours_total, str):
                    h, m, s = map(int, worked_hours_total.split(":"))
                    worked_hours_total = timedelta(hours=h, minutes=m, seconds=s)
                worked_hours_in_hours = worked_hours_total.total_seconds() / 3600

                # Final deduction
                final_deduction = deduction_points + int(worked_hours_in_hours)
                if final_deduction > 10:
                    final_deduction = 10
                
                if final_deduction < 0:
                    final_deduction = 0

                # Update points in table
                update_points_query = """
                    UPDATE public.attendance
                    SET points = %s
                    WHERE emp_code = %s AND date = %s
                """
                cur.execute(update_points_query, (final_deduction, emp_code, yesterday))
                conn.commit()
                logging.info(f"Updated points for {emp_code}: {final_deduction}")

            # Display result
            logging.info(f"Attendance: {attendance}")

    except Exception as e:
        logging.exception(f"Error processing attendance: {e}")

conn.close()
logging.info("Attendance processing completed.")
