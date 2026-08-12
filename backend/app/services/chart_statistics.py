import pandas as pd


def generate_chart_statistics(
    df: pd.DataFrame,
    x_column: str,
    y_column: str = None
):

    # ------------------------------------------------------
    # Validate X column
    # ------------------------------------------------------

    if x_column is None or x_column not in df.columns:

        return {
            "success": False,
            "message": f"Column '{x_column}' not found."
        }

    # ------------------------------------------------------
    # Build columns used
    # ------------------------------------------------------

    columns = [x_column]

    if y_column is not None and y_column in df.columns:
        columns.append(y_column)

    # ------------------------------------------------------
    # Basic statistics structure
    # ------------------------------------------------------

    statistics = {
        "rows_used": int(len(df)),
        "columns_used": columns,
        "null_values": {},
        "unique_values": {},
        "data_types": {},
        "numeric_summary": {}
    }

    # ------------------------------------------------------
    # Calculate statistics
    # ------------------------------------------------------

    for column in columns:

        series = df[column]

        # ----------------------------------------------
        # Null values
        # ----------------------------------------------

        statistics["null_values"][column] = int(
            series.isnull().sum()
        )

        # ----------------------------------------------
        # Unique values
        # ----------------------------------------------

        statistics["unique_values"][column] = int(
            series.nunique(dropna=True)
        )

        # ----------------------------------------------
        # Data type
        # ----------------------------------------------

        statistics["data_types"][column] = str(
            series.dtype
        )

        # ----------------------------------------------
        # Numeric summary
        # ----------------------------------------------

        if pd.api.types.is_numeric_dtype(series):

            numeric_values = pd.to_numeric(
                series,
                errors="coerce"
            ).dropna()

            if not numeric_values.empty:

                statistics["numeric_summary"][column] = {
                    "minimum": float(
                        numeric_values.min()
                    ),

                    "maximum": float(
                        numeric_values.max()
                    ),

                    "mean": float(
                        numeric_values.mean()
                    ),

                    "median": float(
                        numeric_values.median()
                    ),

                    "standard_deviation": float(
                        numeric_values.std()
                    ) if len(numeric_values) > 1 else 0.0
                }

    # ------------------------------------------------------
    # Return
    # ------------------------------------------------------

    return {
        "success": True,
        "statistics": statistics
    }