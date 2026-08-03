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

    chart_type = chart_type.lower()

    # Validate columns
    if x_column not in df.columns:
        return {
            "success": False,
            "message": f"Column '{x_column}' not found."
        }

    if chart_type not in ["histogram", "pie", "box"]:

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

    # Generate unique filename
    chart_id = str(uuid.uuid4())
    filename = f"{chart_id}.png"
    filepath = os.path.join(CHART_FOLDER, filename)

    plt.figure(figsize=(10, 6))

    if chart_type == "bar":

        plt.bar(df[x_column], df[y_column])
        plt.xlabel(x_column)
        plt.ylabel(y_column)

    elif chart_type == "line":

        plt.plot(df[x_column], df[y_column], marker="o")
        plt.xlabel(x_column)
        plt.ylabel(y_column)

    elif chart_type == "scatter":

        plt.scatter(df[x_column], df[y_column])
        plt.xlabel(x_column)
        plt.ylabel(y_column)

    elif chart_type == "histogram":

        plt.hist(df[x_column], bins=10)
        plt.xlabel(x_column)
        plt.ylabel("Frequency")

    elif chart_type == "pie":

        counts = df[x_column].value_counts()

        plt.pie(
            counts,
            labels=counts.index,
            autopct="%1.1f%%"
        )

    elif chart_type == "box":

        plt.boxplot(df[x_column])
        plt.ylabel(x_column)

    else:

        return {
            "success": False,
            "message": "Unsupported chart type."
        }

    plt.title(chart_type.capitalize())
    plt.tight_layout()

    plt.savefig(filepath)
    plt.close()

    return {
        "success": True,
        "chart_id": chart_id,
        "chart_type": chart_type,
        "file_name": filename,
        "file_path": filepath,
        "download_url": f"/visualization/download/{chart_id}"
    }