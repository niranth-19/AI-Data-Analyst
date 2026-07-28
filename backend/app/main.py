from fastapi import FastAPI
from app.routes import upload
from app.routes import clean
from app.routes import filter

app = FastAPI(
    title="AI Data Analyst API",
    description="Backend API for AI Data Analyst",
    version="1.0.0"
)

app.include_router(upload.router)
app.include_router(clean.router)
app.include_router(filter.router)

@app.get("/")
def home():
    return {
        "message": "Welcome to AI Data Analyst Backend",
        "status": "Running"
    }