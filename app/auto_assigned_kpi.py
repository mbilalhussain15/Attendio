import psycopg
from psycopg.rows import dict_row
import pyodbc
from datetime import date
import logging
import os

# ----------------- Configuration -----------------
LOG_FILE = os.path.join(os.path.dirname(__file__), "attendance_log_ranking.txt")

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    filemode='w',
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# ----------------- Date Calculation -----------------
today = date.today()

if today.month == 1:
    prev_month = 12
    prev_year = today.year - 1
else:
    prev_month = today.month - 1
    prev_year = today.year

month_key = f"{prev_year}-{str(prev_month).zfill(2)}"

logging.info(f"MonthKey: {month_key}")

# ----------------- PostgreSQL Connection -----------------
pg_conn = psycopg.connect(
    host="192.168.20.186",
    port=5432,
    dbname="InternalCommunicationSystem",
    user="admin",
    password="admin123",
    row_factory=dict_row
)

# ----------------- SQL Server Connection -----------------
sql_conn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=ha_crm_listener.itecknologi.internal;"
    "DATABASE=ERP_Tracking;"
    "UID=crm;"
    "PWD=sadoIOJDDAS03209203@$#%;"
)

try:
    with pg_conn.cursor() as pg_cur, sql_conn.cursor() as sql_cur:

        # 🔹 Fetch all employees KPI from PostgreSQL
        pg_query = """
            SELECT emp_code, ROUND(final_kpi_pct) AS kpi_points
            FROM public.attendance_summary 
            WHERE year = %s AND month_num = %s
        """

        pg_cur.execute(pg_query, (prev_year, prev_month))
        results = pg_cur.fetchall()

        logging.info(f"Total records fetched: {len(results)}")

        # 🔹 Update SQL Server KPI_ENTRY
        update_query = """
        UPDATE ke
        SET ke.ManagerMarks = ?
        FROM KPI_ENTRY ke
        INNER JOIN KPI_HISTORY kh ON kh.KHID = ke.KHID
        INNER JOIN USERS u ON u.U_ID = kh.UID
        WHERE 
            ke.TaskName = 'Attendance & Discipline'
            AND kh.MonthKey = ?
            AND u.EMPLOYEE_ID = ?
        """

        for row in results:
            emp_code = row['emp_code']
            kpi_points = row['kpi_points']

            sql_cur.execute(update_query, (kpi_points, month_key, emp_code))

            logging.info(f"Updated {emp_code} → {kpi_points}")

            sql_conn.commit()
        print("✅ KPI update completed successfully.")

except Exception as e:
    logging.error(f"Error: {str(e)}")
    print("Error:", e)

finally:
    pg_conn.close()
    sql_conn.close()
    logging.info("Connections closed.")