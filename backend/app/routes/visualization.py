from fastapi import APIRouter
from fastapi.responses import FileResponse
import os

from app.storage.dataset_store import get_dataset

from app.services.chart_generator import generate_chart
from app.services.chart_statistics import generate_chart_statistics
from app.services.chart_insights import generate_chart_insights

router = APIRouter(
    prefix="/visualization",
    tags=["Visualization"]
)


@router.post("/chart")
async def create_visualization(
    dataset_id: str,
    chart_type: str,
    x_column: str,
    y_column: str = None
):

    df = get_dataset(dataset_id)

    if df is None:
        return {
            "success": False,
            "message": "Dataset not found."
        }

    chart = generate_chart(
        df=df,
        chart_type=chart_type,
        x_column=x_column,
        y_column=y_column
    )

    if not chart["success"]:
        return chart

    statistics = generate_chart_statistics(
        df=df,
        x_column=x_column,
        y_column=y_column
    )

    insights = generate_chart_insights(
        df=df,
        chart_type=chart_type,
        x_column=x_column,
        y_column=y_column
    )

    return {
        "success": True,
        "chart": {
            "chart_id": chart["chart_id"],
            "chart_type": chart["chart_type"],
            "file_name": chart["file_name"],
            "download_url": chart["download_url"]
        },
        "statistics": statistics["statistics"],
        "insights": insights["insights"]
    }


@router.get("/download/{chart_id}")
async def download_chart(chart_id: str):

    filepath = f"app/charts/{chart_id}.png"

    if not os.path.exists(filepath):
        return {
            "success": False,
            "message": "Chart not found."
        }

    return FileResponse(
        path=filepath,
        filename=f"{chart_id}.png",
        media_type="image/png"
    )