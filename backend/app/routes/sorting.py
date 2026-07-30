from fastapi import APIRouter

from app.storage.dataset_store import get_dataset
from app.services.sorting import sort_data

router = APIRouter(
    prefix="/sort",
    tags=["Data Sorting"]
)


@router.post("/")
async def sorting(
    dataset_id: str,
    columns: str,
    order: str = "asc"
):

    df = get_dataset(dataset_id)

    if df is None:
        return {
            "success": False,
            "message": "Dataset not found."
        }

    return sort_data(
        df=df,
        columns=columns,
        order=order
    )