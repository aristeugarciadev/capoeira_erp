from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import engine
from .models import Base

from .routes.auth_routes import router as auth_router
from .routes.routes_events import router as events_router
from .routes.students_routes import router as students_router
from .routes.instructors_routes import router as instructors_router
from .routes.enrollments_routes import router as enrollments_router
from .routes.attendance_routes import router as attendance_router
from .routes.payments_routes import router as payments_router
from .routes.graduation_routes import router as graduation_router

from .routes.reports_routes import router as reports_router
from .routes.reports_instructor_dashboard import router as reports_instructor_dashboard_router

app = FastAPI(
    title="ERP Capoeira",
    description="Sistema de gerenciamento completo para academias de Capoeira",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🔹 CRIA AS TABELAS
Base.metadata.create_all(bind=engine)

app.include_router(auth_router, prefix="/auth", tags=["Auth"])
app.include_router(events_router)
app.include_router(students_router)
app.include_router(instructors_router)
app.include_router(enrollments_router)
app.include_router(attendance_router)
app.include_router(payments_router)
app.include_router(graduation_router)
app.include_router(reports_router)
app.include_router(reports_instructor_dashboard_router)

@app.get("/")
def home():
    return {"status": "ERP Capoeira rodando 🚀"}
