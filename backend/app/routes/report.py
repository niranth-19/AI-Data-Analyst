from fastapi import APIRouter
from fastapi.responses import FileResponse
import os

from app.storage.dataset_store import get_dataset

from app.services.dataset_summary import build_dataset_summary
from app.services.data_quality import detect_data_quality
from app.services.ai_service import ask_groq
from app.services.report_generator import generate_report

router = APIRouter(
    prefix="/report",
    tags=["Analysis Report"]
)


@router.post("/generate")
async def generate_analysis_report(dataset_id: str):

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

Give a short professional summary of this dataset.

Dataset Summary:
{summary}

Data Quality:
{quality}
"""

    ai_result = ask_groq(prompt)

    if not ai_result["success"]:
        return ai_result

    report = generate_report(
        dataset_summary=summary,
        data_quality=quality,
        ai_summary=ai_result["response"],
        chart_path=None
    )

    return {
        "success": True,
        "report_id": report["report_id"],
        "download_url": f"/report/download/{report['report_id']}"
    }


@router.get("/download/{report_id}")
async def download_report(report_id: str):

    filepath = f"app/reports/{report_id}.pdf"

    if not os.path.exists(filepath):

        return {
            "success": False,
            "message": "Report not found."
        }

    return FileResponse(
        path=filepath,
        filename=f"{report_id}.pdf",
        media_type="application/pdf"
    )