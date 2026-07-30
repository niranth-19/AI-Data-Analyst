import pandas as pd
from fastapi.encoders import jsonable_encoder


def sort_data(
    df: pd.DataFrame,
    columns: str,
    order: str = "asc"
):

    try:

        sort_columns = [
            col.strip()
            for col in columns.split(",")
        ]

        for col in sort_columns:

            if col not in df.columns:
                return {
                    "success": False,
                    "message": f"Column '{col}' not found."
                }

        ascending = order.lower() == "asc"

        sorted_df = df.sort_values(
            by=sort_columns,
            ascending=ascending,
            na_position="last"
        )

        response = {
            "success": True,
            "sort_order": order.lower(),
            "sorted_by": sort_columns,
            "rows": int(len(sorted_df)),
            "data": sorted_df.fillna("").to_dict(orient="records")
        }

        return jsonable_encoder(response)

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }