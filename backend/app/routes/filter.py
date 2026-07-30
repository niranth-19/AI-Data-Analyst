from fastapi import APIRouter

from app.storage.dataset_store import get_dataset
from app.services.data_filter import universal_filter

router = APIRouter(
    prefix="/filter",
    tags=["Data Filtering"]
)


@router.post("/")
async def filter_data(
    dataset_id: str,
    column: str,
    operator: str,
    value: str = None,
    min_value: str = None,
    max_value: str = None
):

    df = get_dataset(dataset_id)

    if df is None:
        return {
            "success": False,
            "message": "Dataset not found."
        }

    return universal_filter(
        df=df,
        column=column,
        operator=operator,
        value=value,
        min_value=min_value,
        max_value=max_value
    )