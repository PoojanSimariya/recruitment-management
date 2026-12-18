from fastapi import FastAPI

app = FastAPI(
    title="Recruitment Management API",
    description="Backend APIs for managing the recruitment process",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "message": "Recruitment Management API is running!"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
