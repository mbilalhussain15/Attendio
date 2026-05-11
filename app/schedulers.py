from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
import logging
import asyncio
from concurrent.futures import ThreadPoolExecutor
import time
from app.services.location_tracking_service import LocationTrackingService
from app.db.postgres import get_pg_db, get_pg_session
from app.db.sqlserver import get_mssql_db
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)



scheduler = AsyncIOScheduler(timezone="UTC")
executor = ThreadPoolExecutor(max_workers=2)

# ---------------- RUNNERS ---------------- #

def run_track_employee_locations():
    asyncio.run(track_employee_locations())


def run_mark_attendance():
    asyncio.run(mark_attendance())



async def track_employee_locations():
    logger.info("Location fetching job started")

    pg_db = get_pg_session()
    mssql_db = get_mssql_db()  # ✅ FIXED

    try:
        service = LocationTrackingService(mssql_db, pg_db)
        await service.notification_and_update()
    except Exception as e:
        logger.exception("Error during location tracking")
    finally:
        pg_db.close()
        mssql_db.close()

    logger.info("Location fetching job ended")


async def mark_attendance():
    start = time.time()
    logger.info("Mark Attendance Job Started")
    pg_db = get_pg_session()
    mssql_db = get_mssql_db() 

    try:
        service = LocationTrackingService(mssql_db, pg_db)
        await service.track_and_mark()
    except Exception as e:
        logger.exception("Error during location tracking")
    finally:
        pg_db.close()
        mssql_db.close()
    duration = time.time() - start
    logger.info(f"Mark Attendance Job ended - took {duration:.2f} seconds")
    logger.info("attendance fetching job ended")

def start_location_scheduler():
    if not scheduler.running:
        # scheduler.add_job(
        #     lambda: executor.submit(run_track_employee_locations),
        #     trigger=IntervalTrigger(minutes=1),
        #     id="location_job",
        #     replace_existing=True,
        #     coalesce=True,
        #     max_instances=1,
        # )

        scheduler.add_job(
            run_mark_attendance,
            trigger=IntervalTrigger(minutes=1),
            id="attendance_job",
            replace_existing=True,
            coalesce=True,
            max_instances=1,
        )

        # scheduler.add_job(
        #     lambda: executor.submit(run_notify_employees),
        #     trigger = IntervalTrigger(minutes = 3),
        #     id = "notify_emp_job",
        #     replace_existing=True,
        #     coalesce=True,
        #     max_instances=1,
        # )
        scheduler.start()
        # logger.info("Location tracking scheduler started")


def stop_location_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
        executor.shutdown(wait=False)
        logger.info("Location tracking scheduler stopped")
