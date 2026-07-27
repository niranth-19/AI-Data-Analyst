import pandas as pd


def remove_duplicates(df: pd.DataFrame):
    original_rows = len(df)

    df = df.drop_duplicates()

    removed_rows = original_rows - len(df)

    return {
        "cleaned_dataframe": df,
        "removed_duplicates": removed_rows,
        "remaining_rows": len(df)
    }


def fill_missing_values(df: pd.DataFrame, value):
    missing_before = int(df.isnull().sum().sum())

    df = df.fillna(value)

    missing_after = int(df.isnull().sum().sum())

    return {
        "cleaned_dataframe": df,
        "missing_before": missing_before,
        "missing_after": missing_after
    }