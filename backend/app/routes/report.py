from fastapi import APIRouter
from fastapi.responses import FileResponse
import os

from app.storage.dataset_store import get_dataset

from app.services.dataset_summary import build_dataset_summary
from app.services.data_quality import detect_data_quality
from app.services.ai_service import ask_groq
from app.services.report_generator import generate_report
from app.history.history_store import save_history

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
You are an expert AI Data Analyst.

Generate a professional dataset analysis report.

IMPORTANT RULES:

1. Do NOT use Markdown symbols such as **, ##, *, or _.
2. Return plain text only.
3. Write in a professional business report style.
4. Keep the report concise and easy to read.
5. Use the following exact structure:

Professional Summary

(Write 2-3 short paragraphs describing the dataset.)

Key Findings

1. Data Quality
- Mention missing values.
- Mention unusual records or outliers.

2. Dataset Information
- Mention number of rows.
- Mention important columns.
- Mention data types.

3. Statistical Insights
- Mention averages or important statistics.
- Mention interesting observations.

4. Recommendations
- Suggest any useful data cleaning or further analysis.

Conclusion

(Write one short concluding paragraph.)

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

    save_history(
        dataset_name=f"{dataset_id}.csv",
        action="Report Generated",
        details="AI Analysis Report generated successfully."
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