import pandas as pd


def detect_data_quality(df: pd.DataFrame):

    missing_values = df.isnull().sum().to_dict()

    unusual_records = {}

    numeric_columns = df.select_dtypes(include=["number"]).columns

    for column in numeric_columns:

        q1 = df[column].quantile(0.25)
        q3 = df[column].quantile(0.75)

        iqr = q3 - q1

        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr

        outliers = df[
            (df[column] < lower) |
            (df[column] > upper)
        ]

        unusual_records[column] = {
            "outlier_count": len(outliers),
            "lower_limit": float(lower),
            "upper_limit": float(upper)
        }

    return {
        "success": True,
        "missing_values": missing_values,
        "unusual_records": unusual_records
    }