from fastapi import APIRouter, UploadFile, File
import pandas as pd
from pathlib import Path

from app.services.data_filter import universal_filter

router = APIRouter(
    prefix="/filter",
    tags=["Universal Filter"]
)


@router.post("/")
async def filter_data(
    file: UploadFile = File(...),
    column: str = "",
    operator: str = "",
    value: str = "",
    min_value: float = None,
    max_value: float = None
):
    extension = Path(file.filename).suffix.lower()

    if extension == ".csv":
        df = pd.read_csv(file.file)

    elif extension in [".xlsx", ".xls"]:
        df = pd.read_excel(file.file)

    else:
        return {
            "success": False,
            "message": "Unsupported file type"
        }

    result = universal_filter(
        df=df,
        column=column,
        operator=operator,
        value=value,
        min_value=min_value,
        max_value=max_value
    )

    return result