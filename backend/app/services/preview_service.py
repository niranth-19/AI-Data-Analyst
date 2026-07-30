import pandas as pd
from fastapi.encoders import jsonable_encoder


def get_head(df: pd.DataFrame, rows: int = 5):
    response = {
        "success": True,
        "rows": rows,
        "data": df.head(rows).fillna("").to_dict(orient="records")
    }

    return jsonable_encoder(response)


def get_tail(df: pd.DataFrame, rows: int = 5):
    response = {
        "success": True,
        "rows": rows,
        "data": df.tail(rows).fillna("").to_dict(orient="records")
    }

    return jsonable_encoder(response)


def get_sample(df: pd.DataFrame, rows: int = 5):

    rows = min(rows, len(df))

    response = {
        "success": True,
        "rows": rows,
        "data": df.sample(rows).fillna("").to_dict(orient="records")
    }

    return jsonable_encoder(response)


def get_dataset_info(df: pd.DataFrame):

    memory = round(df.memory_usage(deep=True).sum() / 1024, 2)

    response = {
        "success": True,
        "total_rows": int(df.shape[0]),
        "total_columns": int(df.shape[1]),
        "column_names": list(df.columns),
        "data_types": df.dtypes.astype(str).to_dict(),
        "missing_values": df.isnull().sum().to_dict(),
        "duplicate_rows": int(df.duplicated().sum()),
        "memory_usage_kb": memory
    }

    return jsonable_encoder(response)