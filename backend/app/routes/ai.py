from fastapi import APIRouter

from app.storage.dataset_store import get_dataset
from app.services.ai_service import ask_groq
from app.services.dataset_summary import build_dataset_summary
from app.services.data_quality import detect_data_quality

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
If the user asks about missing values or unusual records,
use the information provided above.
"""

    result = ask_groq(prompt)

    return result