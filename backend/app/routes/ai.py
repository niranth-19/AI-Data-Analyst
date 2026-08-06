from fastapi import APIRouter

from app.storage.dataset_store import get_dataset

from app.services.ai_service import ask_groq
from app.services.dataset_summary import build_dataset_summary
from app.services.data_quality import detect_data_quality
from app.services.chart_parser import parse_chart_request
from app.services.chart_generator import generate_chart

router = APIRouter(
    prefix="/ai",
    tags=["AI Data Analyst"]
)


@router.post("/chat")
async def chat_with_ai(
    dataset_id: str,
    question: str
):

    df = get_dataset(dataset_id)

    if df is None:
        return {
            "success": False,
            "message": "Dataset not found."
        }

    # -----------------------------
    # Check if user requested a chart
    # -----------------------------
    chart_request = parse_chart_request(
    question,
    list(df.columns)
)

    if chart_request["chart_type"] is not None:

        result = generate_chart(
            df=df,
            chart_type=chart_request["chart_type"],
            x_column=chart_request["x_column"],
            y_column=chart_request["y_column"]
        )

        if result["success"]:

            return {
                "success": True,
                "type": "chart",
                "chart": result
            }

    # -----------------------------
    # Normal AI Chat
    # -----------------------------
    summary = build_dataset_summary(df)
    quality = detect_data_quality(df)

    prompt = f"""
You are an AI Data Analyst.

Dataset Summary

Rows:
{summary['rows']}

Columns:
{summary['columns']}

Data Types:
{summary['data_types']}

Missing Values:
{quality['missing_values']}

Unusual Records:
{quality['unusual_records']}

Statistics:
{summary['numeric_summary']}

Sample Data:
{summary['sample_data']}

User Question:
{question}

Answer in simple English.
"""

    return ask_groq(prompt)