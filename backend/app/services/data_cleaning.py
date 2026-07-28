import pandas as pd


def remove_duplicates(df: pd.DataFrame):
    original_rows = len(df)

    df = df.drop_duplicates()

    return {
        "cleaned_dataframe": df,
        "removed_duplicates": original_rows - len(df),
        "remaining_rows": len(df)
    }


def fill_missing_values(df: pd.DataFrame, value):
    missing_before = int(df.isnull().sum().sum())

    df = df.fillna(value)

    return {
        "cleaned_dataframe": df,
        "missing_before": missing_before,
        "missing_after": int(df.isnull().sum().sum())
    }


def drop_missing_values(df: pd.DataFrame):
    original_rows = len(df)

    df = df.dropna()

    return {
        "cleaned_dataframe": df,
        "removed_rows": original_rows - len(df),
        "remaining_rows": len(df)
    }


def rename_column(df: pd.DataFrame, old_name: str, new_name: str):
    if old_name not in df.columns:
        return {
            "success": False,
            "message": f"Column '{old_name}' not found."
        }

    df = df.rename(columns={old_name: new_name})

    return {
        "success": True,
        "cleaned_dataframe": df,
        "message": f"Column '{old_name}' renamed to '{new_name}'."
    }


def change_data_type(df: pd.DataFrame, column_name: str, new_type: str):
    if column_name not in df.columns:
        return {
            "success": False,
            "message": f"Column '{column_name}' not found."
        }

    try:
        if new_type.lower() == "int":
            df[column_name] = df[column_name].astype(int)

        elif new_type.lower() == "float":
            df[column_name] = df[column_name].astype(float)

        elif new_type.lower() == "str":
            df[column_name] = df[column_name].astype(str)

        elif new_type.lower() == "datetime":
            df[column_name] = pd.to_datetime(df[column_name])

        else:
            return {
                "success": False,
                "message": "Unsupported data type."
            }

        return {
            "success": True,
            "cleaned_dataframe": df,
            "message": f"Column '{column_name}' converted to {new_type}."
        }

    except Exception as e:
        return {
            "success": False,
            "message": str(e)
        }