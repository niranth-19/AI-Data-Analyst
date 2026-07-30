from fastapi import APIRouter

from app.storage.dataset_store import get_dataset
from app.services.cleaning_suggestions import generate_cleaning_suggestions

router = APIRouter(
    prefix="/clean",
    tags=["Automatic Cleaning Suggestions"]
)


@router.post("/suggestions")
async def cleaning_suggestions(dataset_id: str):

    df = get_dataset(dataset_id)

    if df is None:
        return {
            "success": False,
            "message": "Dataset not found."
        }

    return generate_cleaning_suggestions(df)