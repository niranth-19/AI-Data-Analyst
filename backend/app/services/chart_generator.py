import os
import uuid

import pandas as pd
import matplotlib.pyplot as plt


CHART_FOLDER = "app/charts"

os.makedirs(CHART_FOLDER, exist_ok=True)


def generate_chart(
    df: pd.DataFrame,
    chart_type: str,
    x_column: str,
    y_column: str = None
):

    # ======================================================
    # BASIC VALIDATION
    # ======================================================

    if not chart_type:
        return {
            "success": False,
            "message": "Chart type is missing."
        }

    chart_type = chart_type.lower().strip()

    if x_column is None:
        return {
            "success": False,
            "message": "x_column is required."
        }

    if x_column not in df.columns:
        return {
            "success": False,
            "message": f"Column '{x_column}' not found."
        }

    valid_chart_types = [
        "bar",
        "line",
        "scatter",
        "histogram",
        "pie",
        "box"
    ]

    if chart_type not in valid_chart_types:
        return {
            "success": False,
            "message": "Unsupported chart type."
        }

    # ======================================================
    # VALIDATE Y COLUMN
    # ======================================================

    if chart_type in [
        "line",
        "scatter"
    ]:

        if y_column is None:
            return {
                "success": False,
                "message": "y_column is required."
            }

        if y_column not in df.columns:
            return {
                "success": False,
                "message": f"Column '{y_column}' not found."
            }

    if chart_type == "bar" and y_column is not None:

        if y_column not in df.columns:
            return {
                "success": False,
                "message": f"Column '{y_column}' not found."
            }

    # ======================================================
    # CREATE UNIQUE FILE
    # ======================================================

    chart_id = str(uuid.uuid4())

    filename = f"{chart_id}.png"

    filepath = os.path.join(
        CHART_FOLDER,
        filename
    )

    # ======================================================
    # BAR CHART
    # ======================================================

    if chart_type == "bar":

        # --------------------------------------------------
        # CASE 1:
        # CATEGORY COUNT
        #
        # Example:
        # Show employees by department
        # --------------------------------------------------

        if y_column is None:

            counts = (
                df[x_column]
                .dropna()
                .astype(str)
                .value_counts()
                .sort_values(
                    ascending=False
                )
            )

            if counts.empty:
                return {
                    "success": False,
                    "message": "No valid category data available."
                }

            plt.figure(
                figsize=(
                    max(8, len(counts) * 1.2),
                    6
                )
            )

            bars = plt.bar(
                counts.index,
                counts.values
            )

            plt.xlabel(
                x_column
            )

            plt.ylabel(
                "Employee Count"
            )

            plt.title(
                f"Employees by {x_column}"
            )

            plt.xticks(
                rotation=30,
                ha="right"
            )

            # Add values above bars
            for bar in bars:

                height = bar.get_height()

                plt.text(
                    bar.get_x()
                    + bar.get_width() / 2,
                    height,
                    str(int(height)),
                    ha="center",
                    va="bottom"
                )

        # --------------------------------------------------
        # CASE 2:
        # NUMERIC VALUE BY CATEGORY
        #
        # Example:
        # Show salary by department
        # --------------------------------------------------

        else:

            data = df[
                [x_column, y_column]
            ].copy()

            data[y_column] = pd.to_numeric(
                data[y_column],
                errors="coerce"
            )

            data = data.dropna(
                subset=[
                    x_column,
                    y_column
                ]
            )

            if data.empty:

                return {
                    "success": False,
                    "message": (
                        f"No valid numeric data found "
                        f"in '{y_column}'."
                    )
                }

            # Average numeric value per category
            grouped = (
                data
                .groupby(x_column)[y_column]
                .mean()
                .sort_values(
                    ascending=False
                )
            )

            if grouped.empty:

                return {
                    "success": False,
                    "message": "Unable to group chart data."
                }

            plt.figure(
                figsize=(
                    max(8, len(grouped) * 1.2),
                    6
                )
            )

            bars = plt.bar(
                grouped.index.astype(str),
                grouped.values
            )

            plt.xlabel(
                x_column
            )

            plt.ylabel(
                f"Average {y_column}"
            )

            plt.title(
                f"Average {y_column} by {x_column}"
            )

            plt.xticks(
                rotation=30,
                ha="right"
            )

            # Add values above bars
            for bar in bars:

                height = bar.get_height()

                plt.text(
                    bar.get_x()
                    + bar.get_width() / 2,
                    height,
                    f"{height:,.0f}",
                    ha="center",
                    va="bottom"
                )

    # ======================================================
    # LINE CHART
    # ======================================================

    elif chart_type == "line":

        data = df[
            [x_column, y_column]
        ].copy()

        data[y_column] = pd.to_numeric(
            data[y_column],
            errors="coerce"
        )

        data = data.dropna(
            subset=[
                x_column,
                y_column
            ]
        )

        if data.empty:

            return {
                "success": False,
                "message": "No valid data available."
            }

        plt.figure(
            figsize=(10, 6)
        )

        plt.plot(
            data[x_column].astype(str),
            data[y_column],
            marker="o"
        )

        plt.xlabel(
            x_column
        )

        plt.ylabel(
            y_column
        )

        plt.title(
            f"{y_column} by {x_column}"
        )

        plt.xticks(
            rotation=30,
            ha="right"
        )

    # ======================================================
    # SCATTER PLOT
    # ======================================================

    elif chart_type == "scatter":

        data = df[
            [x_column, y_column]
        ].copy()

        data[x_column] = pd.to_numeric(
            data[x_column],
            errors="coerce"
        )

        data[y_column] = pd.to_numeric(
            data[y_column],
            errors="coerce"
        )

        data = data.dropna(
            subset=[
                x_column,
                y_column
            ]
        )

        if data.empty:

            return {
                "success": False,
                "message": "No valid numeric data available."
            }

        plt.figure(
            figsize=(10, 6)
        )

        plt.scatter(
            data[x_column],
            data[y_column]
        )

        plt.xlabel(
            x_column
        )

        plt.ylabel(
            y_column
        )

        plt.title(
            f"{y_column} vs {x_column}"
        )

    # ======================================================
    # HISTOGRAM
    # ======================================================

    elif chart_type == "histogram":

        values = pd.to_numeric(
            df[x_column],
            errors="coerce"
        ).dropna()

        if values.empty:

            return {
                "success": False,
                "message": (
                    f"Column '{x_column}' "
                    "does not contain numeric data."
                )
            }

        plt.figure(
            figsize=(10, 6)
        )

        plt.hist(
            values,
            bins=10
        )

        plt.xlabel(
            x_column
        )

        plt.ylabel(
            "Frequency"
        )

        plt.title(
            f"Distribution of {x_column}"
        )

    # ======================================================
    # PIE CHART
    # ======================================================

    elif chart_type == "pie":

        counts = (
            df[x_column]
            .dropna()
            .astype(str)
            .value_counts()
        )

        if counts.empty:

            return {
                "success": False,
                "message": "No valid data available."
            }

        # Prevent extremely large pie charts
        if len(counts) > 10:

            counts = counts.head(10)

        plt.figure(
            figsize=(8, 8)
        )

        plt.pie(
            counts.values,
            labels=counts.index,
            autopct="%1.1f%%",
            startangle=90
        )

        plt.title(
            f"Distribution of {x_column}"
        )

    # ======================================================
    # BOX PLOT
    # ======================================================

    elif chart_type == "box":

        values = pd.to_numeric(
            df[x_column],
            errors="coerce"
        ).dropna()

        if values.empty:

            return {
                "success": False,
                "message": (
                    f"Column '{x_column}' "
                    "does not contain numeric data."
                )
            }

        plt.figure(
            figsize=(8, 6)
        )

        plt.boxplot(
            values
        )

        plt.ylabel(
            x_column
        )

        plt.title(
            f"Box Plot of {x_column}"
        )

    # ======================================================
    # LAYOUT
    # ======================================================

    plt.tight_layout()

    # ======================================================
    # SAVE CHART
    # ======================================================

    plt.savefig(
        filepath,
        dpi=150,
        bbox_inches="tight"
    )

    plt.close()

    # ======================================================
    # RETURN RESULT
    # ======================================================

    return {
        "success": True,
        "chart_id": chart_id,
        "chart_type": chart_type,
        "file_name": filename,
        "file_path": filepath,
        "download_url": (
            f"/visualization/download/{chart_id}"
        )
    }