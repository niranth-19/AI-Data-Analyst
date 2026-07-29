import pandas as pd
from fastapi.encoders import jsonable_encoder


def universal_filter(
    df: pd.DataFrame,
    column: str,
    operator: str,
    value=None,
    min_value=None,
    max_value=None
):
    if column not in df.columns:
        return {
            "success": False,
            "message": f"Column '{column}' not found."
        }

    try:

        if operator == "=":
            filtered_df = df[df[column] == value]

        elif operator == "!=":
            filtered_df = df[df[column] != value]

        elif operator == ">":
            filtered_df = df[df[column] > float(value)]

        elif operator == "<":
            filtered_df = df[df[column] < float(value)]

        elif operator == ">=":
            filtered_df = df[df[column] >= float(value)]

        elif operator == "<=":
            filtered_df = df[df[column] <= float(value)]

        elif operator == "between":
            filtered_df = df[
                (df[column] >= float(min_value)) &
                (df[column] <= float(max_value))
            ]

        elif operator == "contains":
            filtered_df = df[
                df[column]
                .astype(str)
                .str.contains(str(value), case=False, na=False)
            ]

        elif operator == "startswith":
            filtered_df = df[
                df[column]
                .astype(str)
                .str.startswith(str(value), na=False)
            ]

        elif operator == "endswith":
            filtered_df = df[
                df[column]
                .astype(str)
                .str.endswith(str(value), na=False)
            ]

        elif operator == "in":

            values = [v.strip() for v in str(value).split(",")]

            filtered_df = df[
                df[column].astype(str).isin(values)
            ]

        elif operator == "not_in":

            values = [v.strip() for v in str(value).split(",")]

            filtered_df = df[
                ~df[column].astype(str).isin(values)
            ]

        elif operator == "is_null":

            filtered_df = df[
                df[column].isnull()
            ]

        elif operator == "is_not_null":

            filtered_df = df[
                df[column].notnull()
            ]

        else:

            return {
                "success": False,
                "message": f"Unsupported operator '{operator}'."
            }

        response = {
            "success": True,
            "operator": operator,
            "rows_found": int(len(filtered_df)),
            "filtered_data": filtered_df.fillna("").to_dict(orient="records")
        }

        return jsonable_encoder(response)

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }