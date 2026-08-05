import pandas as pd


def build_dataset_summary(df: pd.DataFrame):

    summary = {
        "rows": len(df),
        "columns": list(df.columns),
        "data_types": df.dtypes.astype(str).to_dict(),
        "missing_values": df.isnull().sum().to_dict(),
        "numeric_summary": df.describe(include="all").fillna("").to_dict(),
        "sample_data": df.head(10).fillna("").to_dict(orient="records")
    }

    return summary