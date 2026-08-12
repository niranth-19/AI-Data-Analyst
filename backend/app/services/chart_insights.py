import pandas as pd


def generate_chart_insights(
    df: pd.DataFrame,
    chart_type: str,
    x_column: str,
    y_column: str = None
):

    insights = []

    # ======================================================
    # BASIC VALIDATION
    # ======================================================

    if x_column is None or x_column not in df.columns:

        return {
            "success": False,
            "insights": [],
            "message": f"Column '{x_column}' not found."
        }

    # ======================================================
    # TOTAL RECORDS
    # ======================================================

    insights.append(
        f"{len(df)} records were used to generate the chart."
    )

    # ======================================================
    # BAR CHART
    # ======================================================

    if chart_type == "bar":

        # --------------------------------------------------
        # BAR CHART WITH Y COLUMN
        # Example:
        # Show salary by department
        # --------------------------------------------------

        if y_column is not None and y_column in df.columns:

            insights.append(
                f"The bar chart compares '{y_column}' "
                f"across '{x_column}'."
            )

            # Convert Y column to numeric
            numeric_values = pd.to_numeric(
                df[y_column],
                errors="coerce"
            )

            valid_data = df.copy()

            valid_data[y_column] = numeric_values

            valid_data = valid_data.dropna(
                subset=[x_column, y_column]
            )

            if not valid_data.empty:

                # Overall statistics
                average_value = valid_data[y_column].mean()
                maximum_value = valid_data[y_column].max()
                minimum_value = valid_data[y_column].min()

                insights.append(
                    f"Average {y_column}: "
                    f"{average_value:,.2f}"
                )

                insights.append(
                    f"Maximum {y_column}: "
                    f"{maximum_value:,.2f}"
                )

                insights.append(
                    f"Minimum {y_column}: "
                    f"{minimum_value:,.2f}"
                )

                # ------------------------------------------
                # Find highest category
                # ------------------------------------------

                grouped = (
                    valid_data
                    .groupby(x_column)[y_column]
                    .mean()
                    .sort_values(ascending=False)
                )

                if not grouped.empty:

                    highest_category = grouped.index[0]
                    highest_value = grouped.iloc[0]

                    insights.append(
                        f"{highest_category} has the highest "
                        f"average {y_column}: "
                        f"{highest_value:,.2f}."
                    )

        # --------------------------------------------------
        # BAR CHART WITHOUT Y COLUMN
        # Example:
        # Show employees by department
        # --------------------------------------------------

        else:

            insights.append(
                f"The bar chart shows the number of records "
                f"for each '{x_column}'."
            )

            counts = (
                df[x_column]
                .dropna()
                .astype(str)
                .value_counts()
            )

            if not counts.empty:

                highest_category = counts.idxmax()
                highest_count = counts.max()

                insights.append(
                    f"'{highest_category}' has the highest "
                    f"number of records: {highest_count}."
                )

                # Add category counts
                for category, count in counts.items():

                    insights.append(
                        f"{category}: {count} records."
                    )

    # ======================================================
    # LINE CHART
    # ======================================================

    elif chart_type == "line":

        insights.append(
            f"The line chart shows the trend of "
            f"'{y_column}' over '{x_column}'."
        )

        if y_column is not None and y_column in df.columns:

            values = pd.to_numeric(
                df[y_column],
                errors="coerce"
            ).dropna()

            if not values.empty:

                insights.append(
                    f"Average {y_column}: "
                    f"{values.mean():,.2f}"
                )

                insights.append(
                    f"Maximum {y_column}: "
                    f"{values.max():,.2f}"
                )

                insights.append(
                    f"Minimum {y_column}: "
                    f"{values.min():,.2f}"
                )

    # ======================================================
    # SCATTER CHART
    # ======================================================

    elif chart_type == "scatter":

        insights.append(
            f"The scatter chart helps identify the relationship "
            f"between '{x_column}' and '{y_column}'."
        )

        if (
            y_column is not None
            and y_column in df.columns
        ):

            x_values = pd.to_numeric(
                df[x_column],
                errors="coerce"
            )

            y_values = pd.to_numeric(
                df[y_column],
                errors="coerce"
            )

            valid_data = pd.DataFrame({
                "x": x_values,
                "y": y_values
            }).dropna()

            if len(valid_data) >= 2:

                correlation = (
                    valid_data["x"]
                    .corr(valid_data["y"])
                )

                if correlation > 0.7:

                    relationship = "strong positive"

                elif correlation > 0.3:

                    relationship = "moderate positive"

                elif correlation < -0.7:

                    relationship = "strong negative"

                elif correlation < -0.3:

                    relationship = "moderate negative"

                else:

                    relationship = "weak or no"

                insights.append(
                    f"The data shows a "
                    f"{relationship} relationship "
                    f"between '{x_column}' and "
                    f"'{y_column}' "
                    f"(correlation: {correlation:.2f})."
                )

    # ======================================================
    # HISTOGRAM
    # ======================================================

    elif chart_type == "histogram":

        insights.append(
            f"The histogram shows the distribution "
            f"of '{x_column}'."
        )

        values = pd.to_numeric(
            df[x_column],
            errors="coerce"
        ).dropna()

        if not values.empty:

            insights.append(
                f"Average {x_column}: "
                f"{values.mean():,.2f}"
            )

            insights.append(
                f"Minimum {x_column}: "
                f"{values.min():,.2f}"
            )

            insights.append(
                f"Maximum {x_column}: "
                f"{values.max():,.2f}"
            )

            insights.append(
                f"Median {x_column}: "
                f"{values.median():,.2f}"
            )

    # ======================================================
    # PIE CHART
    # ======================================================

    elif chart_type == "pie":

        insights.append(
            f"The pie chart shows the proportion "
            f"of each value in '{x_column}'."
        )

        counts = (
            df[x_column]
            .dropna()
            .astype(str)
            .value_counts()
        )

        if not counts.empty:

            total = counts.sum()

            largest_category = counts.idxmax()
            largest_count = counts.max()

            percentage = (
                largest_count / total
            ) * 100

            insights.append(
                f"'{largest_category}' is the largest "
                f"category with {largest_count} records "
                f"({percentage:.1f}%)."
            )

    # ======================================================
    # BOX PLOT
    # ======================================================

    elif chart_type == "box":

        insights.append(
            f"The box plot shows the spread and possible "
            f"outliers in '{x_column}'."
        )

        values = pd.to_numeric(
            df[x_column],
            errors="coerce"
        ).dropna()

        if not values.empty:

            insights.append(
                f"Median {x_column}: "
                f"{values.median():,.2f}"
            )

            insights.append(
                f"Minimum {x_column}: "
                f"{values.min():,.2f}"
            )

            insights.append(
                f"Maximum {x_column}: "
                f"{values.max():,.2f}"
            )

            insights.append(
                f"Standard deviation: "
                f"{values.std():,.2f}"
            )

    # ======================================================
    # RETURN
    # ======================================================

    return {
        "success": True,
        "insights": insights
    }