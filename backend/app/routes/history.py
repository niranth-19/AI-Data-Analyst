from fastapi import APIRouter

from app.history.history_store import get_history

router = APIRouter(
    prefix="/history",
    tags=["Analysis History"]
)


@router.get("/")
async def analysis_history():

    history = get_history()

    return {
        "success": True,
        "total_records": len(history),
        "history": history
    }