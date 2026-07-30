from fastapi import APIRouter, UploadFile, File
import pandas as pd
from pathlib import Path

from app.storage.dataset_store import save_dataset

router = APIRouter(
    prefix="/upload",
    tags=["File Upload"]
)


@router.post("/")
async def upload_file(file: UploadFile = File(...)):

    try:

        extension = Path(file.filename).suffix.lower()

        if extension == ".csv":
            df = pd.read_csv(file.file)

        elif extension in [".xlsx", ".xls"]:
            df = pd.read_excel(file.file)

        else:
            return {
                "success": False,
                "message": "Unsupported file format. Please upload CSV or Excel."
            }

        dataset_id = save_dataset(df)

        return {
            "success": True,
            "dataset_id": dataset_id,
            "filename": file.filename,
            "rows": len(df),
            "columns": list(df.columns),
            "message": "Dataset uploaded successfully."
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }