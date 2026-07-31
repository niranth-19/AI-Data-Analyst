from fastapi import APIRouter
from fastapi.responses import FileResponse

from app.storage.dataset_store import get_dataset
from app.services.export_dataset import (
    export_csv,
    export_excel
)

router = APIRouter(
    prefix="/export",
    tags=["Export Dataset"]
)


@router.get("/csv")
async def download_csv(dataset_id: str):

    df = get_dataset(dataset_id)

    if df is None:
        return {
            "success": False,
            "message": "Dataset not found."
        }

    filepath = export_csv(df)

    return FileResponse(
        path=filepath,
        filename="cleaned_dataset.csv",
        media_type="text/csv"
    )


@router.get("/excel")
async def download_excel(dataset_id: str):

    df = get_dataset(dataset_id)

    if df is None:
        return {
            "success": False,
            "message": "Dataset not found."
        }

    filepath = export_excel(df)

    return FileResponse(
        path=filepath,
        filename="cleaned_dataset.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )