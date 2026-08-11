import pandas as pd


# ============================================================
# REMOVE DUPLICATES
# ============================================================

def remove_duplicates(df: pd.DataFrame):

    original_rows = len(df)

    df = df.drop_duplicates()

    return {
        "cleaned_dataframe": df,
        "removed_duplicates": original_rows - len(df),
        "remaining_rows": len(df)
    }


# ============================================================
# FILL MISSING VALUES
# ============================================================

def fill_missing_values(df: pd.DataFrame, value):

    missing_before = int(
        df.isnull().sum().sum()
    )

    df = df.fillna(value)

    missing_after = int(
        df.isnull().sum().sum()
    )

    return {
        "cleaned_dataframe": df,
        "missing_before": missing_before,
        "missing_after": missing_after
    }


# ============================================================
# DROP MISSING VALUES
# ============================================================

def drop_missing_values(df: pd.DataFrame):

    original_rows = len(df)

    df = df.dropna()

    return {
        "cleaned_dataframe": df,
        "removed_rows": original_rows - len(df),
        "remaining_rows": len(df)
    }


# ============================================================
# RENAME COLUMN
# ============================================================

def rename_column(
    df: pd.DataFrame,
    old_name: str,
    new_name: str
):

    if old_name not in df.columns:

        return {
            "success": False,
            "message": f"Column '{old_name}' not found."
        }

    if not new_name.strip():

        return {
            "success": False,
            "message": "New column name cannot be empty."
        }

    if new_name in df.columns and new_name != old_name:

        return {
            "success": False,
            "message": f"Column '{new_name}' already exists."
        }

    df = df.rename(
        columns={
            old_name: new_name
        }
    )

    return {
        "success": True,
        "cleaned_dataframe": df,
        "message": (
            f"Column '{old_name}' "
            f"renamed to '{new_name}'."
        )
    }


# ============================================================
# CHANGE DATA TYPE
# ============================================================

def change_data_type(
    df: pd.DataFrame,
    column_name: str,
    new_type: str
):

    if column_name not in df.columns:

        return {
            "success": False,
            "message": f"Column '{column_name}' not found."
        }

    try:

        data_type = new_type.lower()

        if data_type == "int":

            df[column_name] = (
                pd.to_numeric(
                    df[column_name],
                    errors="raise"
                ).astype(int)
            )

        elif data_type == "float":

            df[column_name] = (
                pd.to_numeric(
                    df[column_name],
                    errors="raise"
                ).astype(float)
            )

        elif data_type == "str":

            df[column_name] = (
                df[column_name]
                .astype(str)
            )

        elif data_type == "datetime":

            df[column_name] = (
                pd.to_datetime(
                    df[column_name],
                    errors="raise"
                )
            )

        else:

            return {
                "success": False,
                "message": "Unsupported data type."
            }

        return {
            "success": True,
            "cleaned_dataframe": df,
            "message": (
                f"Column '{column_name}' "
                f"converted to {new_type}."
            )
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }


# ============================================================
# REMOVE WHITESPACE
# ============================================================

def remove_whitespace(
    df: pd.DataFrame,
    column_name: str
):

    if column_name not in df.columns:

        return {
            "success": False,
            "message": f"Column '{column_name}' not found."
        }

    try:

        # Only modify text/string columns.
        df[column_name] = (
            df[column_name]
            .apply(
                lambda value:
                value.strip()
                if isinstance(value, str)
                else value
            )
        )

        return {
            "success": True,
            "cleaned_dataframe": df,
            "message": (
                f"Whitespace removed from "
                f"column '{column_name}'."
            )
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }


# ============================================================
# TEXT STANDARDIZATION
# ============================================================

def standardize_text(
    df: pd.DataFrame,
    column_name: str
):

    if column_name not in df.columns:

        return {
            "success": False,
            "message": f"Column '{column_name}' not found."
        }

    try:

        # Standardize text by:
        # 1. Converting to string
        # 2. Removing leading/trailing spaces
        # 3. Converting to title case
        #
        # Example:
        # male -> Male
        # MALE -> Male
        #  male  -> Male

        df[column_name] = (
            df[column_name]
            .apply(
                lambda value:
                value.strip().title()
                if isinstance(value, str)
                else value
            )
        )

        return {
            "success": True,
            "cleaned_dataframe": df,
            "message": (
                f"Text standardized in "
                f"column '{column_name}'."
            )
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }


# ============================================================
# DATE CONVERSION
# ============================================================

def convert_to_datetime(
    df: pd.DataFrame,
    column_name: str
):

    if column_name not in df.columns:

        return {
            "success": False,
            "message": f"Column '{column_name}' not found."
        }

    try:

        df[column_name] = pd.to_datetime(
            df[column_name],
            errors="raise"
        )

        return {
            "success": True,
            "cleaned_dataframe": df,
            "message": (
                f"Column '{column_name}' "
                f"converted to datetime."
            )
        }

    except Exception as e:

        return {
            "success": False,
            "message": (
                f"Unable to convert "
                f"'{column_name}' to datetime: {str(e)}"
            )
        }