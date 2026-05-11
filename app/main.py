import logging
import os

# Setup logging to file
log_file_path = os.path.join(os.path.dirname(__file__), 'attendance_log.txt')
logging.basicConfig(
    filename=log_file_path,
    level=logging.INFO,
    format='%(asctime)s %(levelname)s %(message)s'
)

from fastapi import FastAPI, Request
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.schedulers import start_location_scheduler, stop_location_scheduler
from app.api.auth import router as auth_router
from app.api.fcm import router as fcm_router
from app.api.update_coordinates import router as coordinates_router
from app.api.mark_attendence import router as mark_attendance_router
from app.api.attendance_report import router as report_router
from app.api.new_employee import router as employee_router
from app.api.announcement import router as announcement_router
from app.api.public_holiday import router as public_holiday_router
from app.api.point_deduction import router as point_deduction_router
from app.api.leaves import router as leaves_router
from app.api.department import router as department_router
from app.api.overtime import router as overtime_router
from app.api.zones import router as zone_router




@asynccontextmanager
async def lifespan(app: FastAPI):
    # pass
    # startup
    start_location_scheduler()
    yield
    # shutdown
    stop_location_scheduler()



app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(fcm_router)
app.include_router(coordinates_router)
app.include_router(mark_attendance_router)
app.include_router(report_router)
app.include_router(employee_router)
app.include_router(announcement_router)
app.include_router(public_holiday_router)
app.include_router(point_deduction_router)
app.include_router(leaves_router)
app.include_router(department_router)
app.include_router(overtime_router)
app.include_router(zone_router)



@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    logging.error(f"Validation error: {exc.errors()} for request: {request.url}")
    return JSONResponse(
        status_code=200,  # keep 200 if frontend expects it
        content={
            "success": False,
            "message": "Invalid request payload",
            "errors": [
                {
                    "field": ".".join(map(str, err["loc"][1:])),
                    "message": err["msg"]
                }
                for err in exc.errors()
            ]
        }
    )

