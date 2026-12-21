from fastapi import FastAPI

from app.routes.auth import router as auth_router


app = FastAPI(
    title="Recruitment Management System",
    description="Backend APIs for recruitment process management",
    version="1.0.0",
)

app.include_router(
    auth_router,
    prefix="/api/v1"
)


@app.get("/")
def root():
    return {
        "message": "Recruitment Management API is running"
    }