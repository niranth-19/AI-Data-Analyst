import pandas as pd
from fastapi.encoders import jsonable_encoder


def generate_cleaning_suggestions(df: pd.DataFrame):

    suggestions = []

    # -------------------------
    # Missing Values
    # -------------------------
    for column in df.columns:

        missing_count = int(df[column].isnull().sum())

        if missing_count > 0:

            if pd.api.types.is_numeric_dtype(df[column]):
                recommendation = "Fill missing values using Median."
            else:
                recommendation = "Fill missing values using Mode."

            suggestions.append({
                "type": "missing_values",
                "column": column,
                "count": missing_count,
                "recommendation": recommendation
            })

    # -------------------------
    # Duplicate Rows
    # -------------------------
    duplicate_count = int(df.duplicated().sum())

    if duplicate_count > 0:

        suggestions.append({
            "type": "duplicates",
            "count": duplicate_count,
            "recommendation": "Remove duplicate rows."
        })

    # -------------------------
    # Empty Columns
    # -------------------------
    for column in df.columns:

        if df[column].isnull().all():

            suggestions.append({
                "type": "empty_column",
                "column": column,
                "recommendation": "Remove this empty column."
            })

    # -------------------------
    # Whitespace Check
    # -------------------------
    for column in df.select_dtypes(include="object").columns:

        has_spaces = df[column].astype(str).str.startswith(" ").any() or \
                     df[column].astype(str).str.endswith(" ").any()

        if has_spaces:

            suggestions.append({
                "type": "whitespace",
                "column": column,
                "recommendation": "Trim leading and trailing spaces."
            })

    # -------------------------
    # Inconsistent Text Case
    # -------------------------
    for column in df.select_dtypes(include="object").columns:

        values = df[column].dropna().astype(str)

        if len(values) == 0:
            continue

        lower_unique = values.str.lower().nunique()
        actual_unique = values.nunique()

        if lower_unique < actual_unique:

            suggestions.append({
                "type": "text_standardization",
                "column": column,
                "recommendation": "Standardize text case (Example: Male, male, MALE)."
            })

    # -------------------------
    # Numeric Stored as Text
    # -------------------------
    for column in df.select_dtypes(include="object").columns:

        try:

            pd.to_numeric(df[column])

            suggestions.append({
                "type": "datatype",
                "column": column,
                "recommendation": "Convert column to numeric."
            })

        except:
            pass

    # -------------------------
    # Date Detection
    # -------------------------
    for column in df.select_dtypes(include="object").columns:

        try:

            converted = pd.to_datetime(df[column],
            errors="coerce",
            format="mixed")

            if converted.notnull().sum() > 0:

                suggestions.append({
                    "type": "date_conversion",
                    "column": column,
                    "recommendation": "Convert column to datetime."
                })

        except:
            pass

    response = {
        "success": True,
        "total_suggestions": len(suggestions),
        "suggestions": suggestions
    }

    return jsonable_encoder(response)