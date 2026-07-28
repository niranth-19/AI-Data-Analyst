from fastapi import APIRouter, UploadFile, File
import pandas as pd
from pathlib import Path
import os

from app.services.data_cleaning import (
    remove_duplicates,
    fill_missing_values,
    drop_missing_values,
    rename_column,
    change_data_type
)

router = APIRouter(
    prefix="/clean",
    tags=["Data Cleaning"]
)

UPLOAD_FOLDER = "app/uploads"


@router.post("/remove-duplicates")
async def clean_duplicates(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)

    extension = Path(file.filename).suffix.lower()

    if extension == ".csv":
        df = pd.read_csv(file_path)
    elif extension in [".xlsx", ".xls"]:
        df = pd.read_excel(file_path)
    else:
        return {"error": "Unsupported file type"}

    result = remove_duplicates(df)

    return {
        "message": "Duplicate rows removed successfully",
        "removed_duplicates": result["removed_duplicates"],
        "remaining_rows": result["remaining_rows"]
    }


@router.post("/fill-missing")
async def fill_missing(file: UploadFile = File(...), value: str = ""):
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)

    extension = Path(file.filename).suffix.lower()

    if extension == ".csv":
        df = pd.read_csv(file_path)
    elif extension in [".xlsx", ".xls"]:
        df = pd.read_excel(file_path)
    else:
        return {"error": "Unsupported file type"}

    result = fill_missing_values(df, value)

    return {
        "message": "Missing values filled successfully",
        "missing_before": result["missing_before"],
        "missing_after": result["missing_after"]
    }


@router.post("/drop-missing")
async def drop_missing(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)

    extension = Path(file.filename).suffix.lower()

    if extension == ".csv":
        df = pd.read_csv(file_path)
    elif extension in [".xlsx", ".xls"]:
        df = pd.read_excel(file_path)
    else:
        return {"error": "Unsupported file type"}

    result = drop_missing_values(df)

    return {
        "message": "Rows with missing values removed successfully",
        "removed_rows": result["removed_rows"],
        "remaining_rows": result["remaining_rows"]
    }


@router.post("/rename-column")
async def rename_columns(
    file: UploadFile = File(...),
    old_name: str = "",
    new_name: str = ""
):
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)

    extension = Path(file.filename).suffix.lower()

    if extension == ".csv":
        df = pd.read_csv(file_path)
    elif extension in [".xlsx", ".xls"]:
        df = pd.read_excel(file_path)
    else:
        return {"error": "Unsupported file type"}

    result = rename_column(df, old_name, new_name)

    return {
        "message": result["message"],
        "success": result["success"]
    }


@router.post("/change-datatype")
async def change_datatype(
    file: UploadFile = File(...),
    column_name: str = "",
    new_type: str = ""
):
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)

    extension = Path(file.filename).suffix.lower()

    if extension == ".csv":
        df = pd.read_csv(file_path)
    elif extension in [".xlsx", ".xls"]:
        df = pd.read_excel(file_path)
    else:
        return {"error": "Unsupported file type"}

    result = change_data_type(df, column_name, new_type)

    return {
        "message": result["message"],
        "success": result["success"]
    }