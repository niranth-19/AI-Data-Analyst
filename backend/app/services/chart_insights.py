import pandas as pd


def generate_chart_insights(
    df: pd.DataFrame,
    chart_type: str,
    x_column: str,
    y_column: str = None
):

    insights = []

    # Total records
    insights.append(
        f"{len(df)} records were used to generate the chart."
    )

    # Chart description
    if chart_type == "bar":
        insights.append(
            f"The bar chart compares '{y_column}' across '{x_column}'."
        )

    elif chart_type == "line":
        insights.append(
            f"The line chart shows the trend of '{y_column}' over '{x_column}'."
        )

    elif chart_type == "scatter":
        insights.append(
            f"The scatter chart helps identify relationships between '{x_column}' and '{y_column}'."
        )

    elif chart_type == "histogram":
        insights.append(
            f"The histogram shows the distribution of '{x_column}'."
        )

    elif chart_type == "pie":
        insights.append(
            f"The pie chart shows the proportion of each value in '{x_column}'."
        )

    elif chart_type == "box":
        insights.append(
            f"The box plot helps identify the spread and possible outliers in '{x_column}'."
        )

    # Numeric insights
    if y_column is not None and y_column in df.columns:

        if pd.api.types.is_numeric_dtype(df[y_column]):

            insights.append(
                f"Average {y_column}: {round(df[y_column].mean(), 2)}"
            )

            insights.append(
                f"Maximum {y_column}: {df[y_column].max()}"
            )

            insights.append(
                f"Minimum {y_column}: {df[y_column].min()}"
            )

    return {
        "success": True,
        "insights": insights
    }