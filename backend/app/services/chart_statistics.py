import pandas as pd


def generate_chart_statistics(
    df: pd.DataFrame,
    x_column: str,
    y_column: str = None
):

    columns = [x_column]

    if y_column:
        columns.append(y_column)

    statistics = {
        "rows_used": int(len(df)),
        "columns_used": columns,
        "null_values": {},
        "unique_values": {},
        "data_types": {},
        "numeric_summary": {}
    }

    for column in columns:

        statistics["null_values"][column] = int(
            df[column].isnull().sum()
        )

        statistics["unique_values"][column] = int(
            df[column].nunique()
        )

        statistics["data_types"][column] = str(
            df[column].dtype
        )

        if pd.api.types.is_numeric_dtype(df[column]):

            statistics["numeric_summary"][column] = {
                "minimum": float(df[column].min()),
                "maximum": float(df[column].max()),
                "mean": float(df[column].mean()),
                "median": float(df[column].median()),
                "standard_deviation": float(df[column].std())
            }

    return {
        "success": True,
        "statistics": statistics
    }