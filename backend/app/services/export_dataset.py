import os
import uuid
import pandas as pd

REPORTS_DIR = "app/reports"

os.makedirs(REPORTS_DIR, exist_ok=True)


def export_csv(df: pd.DataFrame):

    filename = f"{uuid.uuid4()}.csv"
    filepath = os.path.join(REPORTS_DIR, filename)

    df.to_csv(filepath, index=False)

    return filepath


def export_excel(df: pd.DataFrame):

    filename = f"{uuid.uuid4()}.xlsx"
    filepath = os.path.join(REPORTS_DIR, filename)

    df.to_excel(filepath, index=False)

    return filepath