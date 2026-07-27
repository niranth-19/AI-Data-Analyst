from fastapi import APIRouter, UploadFile, File
from fastapi.encoders import jsonable_encoder
import pandas as pd
import numpy as np
from pathlib import Path
import os
import shutil

from app.services.data_summary import generate_summary

router = APIRouter(
    prefix="/upload",
    tags=["File Upload"]
)

UPLOAD_FOLDER = "app/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@router.post("/")
async def upload_file(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)

    # Save uploaded file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Read file
    extension = Path(file.filename).suffix.lower()

    if extension == ".csv":
        df = pd.read_csv(file_path)
    elif extension in [".xlsx", ".xls"]:
        df = pd.read_excel(file_path)
    else:
        return {"error": "Unsupported file type"}

    # Replace infinity values with NaN
    df.replace([np.inf, -np.inf], np.nan, inplace=True)

    # Replace NaN with empty string
    df.fillna("", inplace=True)

    # Generate dataset summary
    summary = generate_summary(df)

    response = {
        "message": "File uploaded successfully",
        "filename": file.filename,
        "summary": summary
    }

    return jsonable_encoder(response)