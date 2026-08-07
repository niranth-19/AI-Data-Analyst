from fastapi import FastAPI
from app.routes import upload
from app.routes import clean
from app.routes import filter
from app.routes import preview
from app.routes import cleaning_suggestions
from app.routes import sorting
from app.routes import export
from app.routes import visualization
from app.routes import ai
from app.routes import report
from app.routes import history
from app.database.database import engine
from app.database.models import Base

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Data Analyst API",
    description="Backend API for AI Data Analyst",
    version="1.0.0"
)

app.include_router(upload.router)
app.include_router(clean.router)
app.include_router(filter.router)
app.include_router(preview.router)
app.include_router(cleaning_suggestions.router)
app.include_router(sorting.router)
app.include_router(export.router)
app.include_router(visualization.router)
app.include_router(ai.router)
app.include_router(report.router)
app.include_router(history.router)

@app.get("/")
def home():
    return {
        "message": "Welcome to AI Data Analyst Backend",
        "status": "Running"
    }