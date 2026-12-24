from app.routes.applications import router as applications_router
from fastapi import FastAPI
from app.routes.screening import router as screening_router

from app.routes.auth import router as auth_router
from app.routes.positions import router as positions_router
from app.routes.candidates import router as candidates_router
from app.routes.interviews import router as interviews_router
from app.routes.notifications import router as notifications_router

app = FastAPI(
    title="Recruitment Management System",
    description="Backend APIs for recruitment process management",
    version="1.0.0"
)

app.include_router(auth_router, prefix="/api/v1")
app.include_router(positions_router, prefix="/api/v1")
app.include_router(candidates_router, prefix="/api/v1")

app.include_router(applications_router, prefix="/api/v1")
app.include_router(screening_router, prefix="/api/v1")
app.include_router(interviews_router, prefix="/api/v1")
app.include_router(notifications_router, prefix="/api/v1")


@app.get("/")
def root():
    return {"message": "Recruitment Management API is running"}
