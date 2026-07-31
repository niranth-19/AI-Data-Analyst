from fastapi import APIRouter

from app.storage.dataset_store import get_dataset, update_dataset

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


@router.post("/remove-duplicates")
async def clean_duplicates(dataset_id: str):

    df = get_dataset(dataset_id)

    if df is None:
        return {
            "success": False,
            "message": "Dataset not found."
        }

    result = remove_duplicates(df)

    update_dataset(
        dataset_id,
        result["cleaned_dataframe"]
    )

    return {
        "message": "Duplicate rows removed successfully",
        "removed_duplicates": result["removed_duplicates"],
        "remaining_rows": result["remaining_rows"]
    }


@router.post("/fill-missing")
async def fill_missing(
    dataset_id: str,
    value: str = ""
):

    df = get_dataset(dataset_id)

    if df is None:
        return {
            "success": False,
            "message": "Dataset not found."
        }

    result = fill_missing_values(df, value)

    update_dataset(
        dataset_id,
        result["cleaned_dataframe"]
    )

    return {
        "message": "Missing values filled successfully",
        "missing_before": result["missing_before"],
        "missing_after": result["missing_after"]
    }


@router.post("/drop-missing")
async def drop_missing(dataset_id: str):

    df = get_dataset(dataset_id)

    if df is None:
        return {
            "success": False,
            "message": "Dataset not found."
        }

    result = drop_missing_values(df)

    update_dataset(
        dataset_id,
        result["cleaned_dataframe"]
    )

    return {
        "message": "Rows with missing values removed successfully",
        "removed_rows": result["removed_rows"],
        "remaining_rows": result["remaining_rows"]
    }


@router.post("/rename-column")
async def rename_columns(
    dataset_id: str,
    old_name: str = "",
    new_name: str = ""
):

    df = get_dataset(dataset_id)

    if df is None:
        return {
            "success": False,
            "message": "Dataset not found."
        }

    result = rename_column(df, old_name, new_name)

    if result["success"]:
        update_dataset(
            dataset_id,
            result["cleaned_dataframe"]
        )

    return {
        "message": result["message"],
        "success": result["success"]
    }


@router.post("/change-datatype")
async def change_datatype(
    dataset_id: str,
    column_name: str = "",
    new_type: str = ""
):

    df = get_dataset(dataset_id)

    if df is None:
        return {
            "success": False,
            "message": "Dataset not found."
        }

    result = change_data_type(df, column_name, new_type)

    if result["success"]:
        update_dataset(
            dataset_id,
            result["cleaned_dataframe"]
        )

    return {
        "message": result["message"],
        "success": result["success"]
    }