import pandas as pd


def generate_dataset_insights(df: pd.DataFrame):

    insights = []

    # ======================================================
    # BASIC DATASET SIZE
    # ======================================================

    rows = len(df)
    columns = len(df.columns)

    insights.append(
        f"The dataset contains {rows} rows and {columns} columns."
    )

    # ======================================================
    # MISSING VALUES
    # ======================================================

    missing = df.isnull().sum()

    missing_columns = missing[missing > 0]

    if not missing_columns.empty:

        total_missing = int(
            missing_columns.sum()
        )

        insights.append(
            f"The dataset contains {total_missing} missing values "
            f"across {len(missing_columns)} columns."
        )

        for column, count in missing_columns.items():

            insights.append(
                f"Column '{column}' has {int(count)} missing values."
            )

    else:

        insights.append(
            "The dataset does not contain missing values."
        )

    # ======================================================
    # DUPLICATE ROWS
    # ======================================================

    duplicate_count = int(
        df.duplicated().sum()
    )

    if duplicate_count > 0:

        insights.append(
            f"The dataset contains {duplicate_count} duplicate rows."
        )

    else:

        insights.append(
            "The dataset does not contain duplicate rows."
        )

    # ======================================================
    # NUMERIC COLUMN INSIGHTS
    # ======================================================

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns

    for column in numeric_columns:

        values = pd.to_numeric(
            df[column],
            errors="coerce"
        ).dropna()

        if values.empty:
            continue

        minimum = values.min()
        maximum = values.max()
        average = values.mean()

        insights.append(
            f"For '{column}', the average is "
            f"{average:,.2f}, with a minimum of "
            f"{minimum:,.2f} and a maximum of "
            f"{maximum:,.2f}."
        )

    # ======================================================
    # CATEGORICAL COLUMN INSIGHTS
    # ======================================================

    categorical_columns = df.select_dtypes(
        include=["object", "category"]
    ).columns

    for column in categorical_columns:

        values = df[column].dropna()

        if values.empty:
            continue

        unique_count = values.nunique()

        # Avoid producing too many insights
        if unique_count <= 20:

            most_common = (
                values.value_counts()
                .head(1)
            )

            if not most_common.empty:

                common_value = most_common.index[0]
                common_count = most_common.iloc[0]

                insights.append(
                    f"Column '{column}' contains "
                    f"{unique_count} unique values. "
                    f"The most common value is "
                    f"'{common_value}' with "
                    f"{common_count} records."
                )

    # ======================================================
    # RETURN
    # ======================================================

    return {
        "success": True,
        "insights": insights
    }