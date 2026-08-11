from fastapi import APIRouter
import pandas as pd

from app.storage.dataset_store import (
    get_dataset,
    update_dataset
)

from app.services.data_cleaning import (
    remove_duplicates,
    fill_missing_values,
    drop_missing_values,
    rename_column,
    change_data_type,
    remove_whitespace,
    standardize_text,
    convert_to_datetime
)

from app.services.cleaning_suggestions import (
    generate_cleaning_suggestions
)


router = APIRouter(
    prefix="/clean",
    tags=["Data Cleaning"]
)


# ============================================================
# CLEANING SUGGESTIONS
# ============================================================

@router.post("/suggestions")
async def cleaning_suggestions(
    dataset_id: str
):

    df = get_dataset(dataset_id)

    if df is None:

        return {
            "success": False,
            "message": "Dataset not found."
        }

    return generate_cleaning_suggestions(df)


# ============================================================
# REMOVE DUPLICATES
# ============================================================

@router.post("/remove-duplicates")
async def clean_duplicates(
    dataset_id: str
):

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
        "success": True,
        "message": (
            "Duplicate rows removed successfully"
        ),
        "removed_duplicates":
            result["removed_duplicates"],
        "remaining_rows":
            result["remaining_rows"]
    }


# ============================================================
# FILL MISSING VALUES
# ============================================================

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

    if value == "":

        return {
            "success": False,
            "message": (
                "Please provide a value."
            )
        }

    result = fill_missing_values(
        df,
        value
    )

    update_dataset(
        dataset_id,
        result["cleaned_dataframe"]
    )

    return {
        "success": True,
        "message": (
            "Missing values filled successfully"
        ),
        "missing_before":
            result["missing_before"],
        "missing_after":
            result["missing_after"]
    }


# ============================================================
# DROP MISSING ROWS
# ============================================================

@router.post("/drop-missing")
async def drop_missing(
    dataset_id: str
):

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
        "success": True,
        "message": (
            "Rows with missing values "
            "removed successfully"
        ),
        "removed_rows":
            result["removed_rows"],
        "remaining_rows":
            result["remaining_rows"]
    }


# ============================================================
# RENAME COLUMN
# ============================================================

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

    result = rename_column(
        df,
        old_name,
        new_name
    )

    if result["success"]:

        update_dataset(
            dataset_id,
            result["cleaned_dataframe"]
        )

    return {
        "success":
            result["success"],
        "message":
            result["message"]
    }


# ============================================================
# CHANGE DATA TYPE
# ============================================================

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

    result = change_data_type(
        df,
        column_name,
        new_type
    )

    if result["success"]:

        update_dataset(
            dataset_id,
            result["cleaned_dataframe"]
        )

    return {
        "success":
            result["success"],
        "message":
            result["message"]
    }


# ============================================================
# REMOVE WHITESPACE
# ============================================================

@router.post("/remove-whitespace")
async def clean_whitespace(
    dataset_id: str,
    column_name: str = ""
):

    df = get_dataset(dataset_id)

    if df is None:

        return {
            "success": False,
            "message": "Dataset not found."
        }

    if not column_name:

        return {
            "success": False,
            "message": (
                "Column name is required."
            )
        }

    result = remove_whitespace(
        df,
        column_name
    )

    if result["success"]:

        update_dataset(
            dataset_id,
            result["cleaned_dataframe"]
        )

    return {
        "success":
            result["success"],
        "message":
            result["message"]
    }


# ============================================================
# TEXT STANDARDIZATION
# ============================================================

@router.post("/standardize-text")
async def clean_text(
    dataset_id: str,
    column_name: str = ""
):

    df = get_dataset(dataset_id)

    if df is None:

        return {
            "success": False,
            "message": "Dataset not found."
        }

    if not column_name:

        return {
            "success": False,
            "message": (
                "Column name is required."
            )
        }

    result = standardize_text(
        df,
        column_name
    )

    if result["success"]:

        update_dataset(
            dataset_id,
            result["cleaned_dataframe"]
        )

    return {
        "success":
            result["success"],
        "message":
            result["message"]
    }


# ============================================================
# DATE CONVERSION
# ============================================================

@router.post("/convert-date")
async def convert_date(
    dataset_id: str,
    column_name: str = ""
):

    df = get_dataset(dataset_id)

    if df is None:

        return {
            "success": False,
            "message": "Dataset not found."
        }

    if not column_name:

        return {
            "success": False,
            "message": (
                "Column name is required."
            )
        }

    result = convert_to_datetime(
        df,
        column_name
    )

    if result["success"]:

        update_dataset(
            dataset_id,
            result["cleaned_dataframe"]
        )

    return {
        "success":
            result["success"],
        "message":
            result["message"]
    }


# ============================================================
# APPLY SUGGESTION
# ============================================================

@router.post("/apply-suggestion")
async def apply_suggestion(
    dataset_id: str,
    suggestion_type: str = "",
    column: str = ""
):

    df = get_dataset(dataset_id)

    if df is None:

        return {
            "success": False,
            "message": "Dataset not found."
        }


    # --------------------------------------------------------
    # Validate suggestion type
    # --------------------------------------------------------

    if not suggestion_type:

        return {
            "success": False,
            "message": (
                "Suggestion type is required."
            )
        }


    # --------------------------------------------------------
    # DUPLICATES
    # --------------------------------------------------------

    if suggestion_type == "duplicates":

        result = remove_duplicates(df)

        update_dataset(
            dataset_id,
            result["cleaned_dataframe"]
        )

        return {
            "success": True,
            "message": (
                "Duplicate rows removed successfully."
            ),
            "removed":
                result["removed_duplicates"]
        }


    # --------------------------------------------------------
    # MISSING VALUES
    # --------------------------------------------------------

    if suggestion_type == "missing_values":

        if not column:

            return {
                "success": False,
                "message": (
                    "Column is required for "
                    "missing value cleaning."
                )
            }

        if column not in df.columns:

            return {
                "success": False,
                "message": (
                    f"Column '{column}' not found."
                )
            }

        missing_count = int(
            df[column].isnull().sum()
        )

        if missing_count == 0:

            return {
                "success": True,
                "message": (
                    f"No missing values found "
                    f"in '{column}'."
                )
            }


        # Numeric column -> median

        if pd.api.types.is_numeric_dtype(
            df[column]
        ):

            median_value = df[column].median()

            df[column] = (
                df[column]
                .fillna(median_value)
            )

            method = "median"


        # Text/date/object column -> mode

        else:

            mode_values = (
                df[column]
                .mode()
            )

            if len(mode_values) > 0:

                mode_value = mode_values.iloc[0]

                df[column] = (
                    df[column]
                    .fillna(mode_value)
                )

                method = "mode"

            else:

                return {
                    "success": False,
                    "message": (
                        f"Unable to determine "
                        f"a value for '{column}'."
                    )
                }


        update_dataset(
            dataset_id,
            df
        )

        return {
            "success": True,
            "message": (
                f"Missing values in '{column}' "
                f"filled using {method}."
            ),
            "column": column,
            "missing_before": missing_count,
            "missing_after": int(
                df[column].isnull().sum()
            )
        }


    # --------------------------------------------------------
    # WHITESPACE
    # --------------------------------------------------------

    if suggestion_type == "whitespace":

        if not column:

            return {
                "success": False,
                "message": (
                    "Column is required."
                )
            }

        result = remove_whitespace(
            df,
            column
        )

        if result["success"]:

            update_dataset(
                dataset_id,
                result["cleaned_dataframe"]
            )

        return {
            "success":
                result["success"],
            "message":
                result["message"]
        }


    # --------------------------------------------------------
    # TEXT STANDARDIZATION
    # --------------------------------------------------------

    if suggestion_type == "text_standardization":

        if not column:

            return {
                "success": False,
                "message": (
                    "Column is required."
                )
            }

        result = standardize_text(
            df,
            column
        )

        if result["success"]:

            update_dataset(
                dataset_id,
                result["cleaned_dataframe"]
            )

        return {
            "success":
                result["success"],
            "message":
                result["message"]
        }


    # --------------------------------------------------------
    # DATE CONVERSION
    # --------------------------------------------------------

    if suggestion_type == "date_conversion":

        if not column:

            return {
                "success": False,
                "message": (
                    "Column is required."
                )
            }

        result = convert_to_datetime(
            df,
            column
        )

        if result["success"]:

            update_dataset(
                dataset_id,
                result["cleaned_dataframe"]
            )

        return {
            "success":
                result["success"],
            "message":
                result["message"]
        }


    # --------------------------------------------------------
    # UNSUPPORTED SUGGESTION
    # --------------------------------------------------------

    return {
        "success": False,
        "message": (
            f"Unsupported suggestion type: "
            f"{suggestion_type}"
        )
    }