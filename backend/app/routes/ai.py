from fastapi import APIRouter

from app.storage.dataset_store import get_dataset

from app.services.ai_service import ask_groq
from app.services.dataset_summary import build_dataset_summary
from app.services.data_quality import detect_data_quality
from app.services.chart_parser import parse_chart_request
from app.services.chart_generator import generate_chart
from app.services.chart_statistics import generate_chart_statistics
from app.services.chart_insights import generate_chart_insights
from app.services.analytics_service import analyze_question
from app.services.dataset_insights import generate_dataset_insights


router = APIRouter(
    prefix="/ai",
    tags=["AI Data Analyst"]
)


@router.post("/chat")
async def chat_with_ai(
    dataset_id: str,
    question: str
):

    # ======================================================
    # GET DATASET
    # ======================================================

    df = get_dataset(dataset_id)

    if df is None:

        return {
            "success": False,
            "message": "Dataset not found."
        }

    # ======================================================
    # GENERATE AUTOMATIC DATASET INSIGHTS
    # ======================================================

    dataset_insights = generate_dataset_insights(df)

    # ======================================================
    # PARSE CHART REQUEST
    # ======================================================

    chart_request = parse_chart_request(
        question,
        list(df.columns)
    )

    print("\n==============================")
    print("AI CHAT DEBUG")
    print("Question:", question)
    print("Columns:", list(df.columns))
    print("Chart Request:", chart_request)
    print("==============================\n")

    # ======================================================
    # IF CHART WAS REQUESTED
    # ======================================================

    if chart_request["chart_type"] is not None:

        print("CHART REQUEST DETECTED")

        print(
            "Chart Type:",
            chart_request["chart_type"]
        )

        print(
            "X Column:",
            chart_request["x_column"]
        )

        print(
            "Y Column:",
            chart_request["y_column"]
        )

        # --------------------------------------------------
        # Validate X column
        # --------------------------------------------------

        if chart_request["x_column"] is None:

            return {
                "success": False,
                "message": (
                    "Unable to determine the "
                    "column for the chart."
                ),
                "type": "chart_error"
            }

        # --------------------------------------------------
        # Generate chart
        # --------------------------------------------------

        result = generate_chart(
            df=df,
            chart_type=chart_request["chart_type"],
            x_column=chart_request["x_column"],
            y_column=chart_request["y_column"]
        )

        print("CHART GENERATOR RESULT:")
        print(result)

        # --------------------------------------------------
        # Show chart error directly
        # --------------------------------------------------

        if not result["success"]:

            return {
                "success": False,
                "type": "chart_error",
                "message": result.get(
                    "message",
                    "Unable to generate chart."
                )
            }

        # ==================================================
        # GENERATE CHART STATISTICS
        # ==================================================

        statistics = generate_chart_statistics(
            df=df,
            x_column=chart_request["x_column"],
            y_column=chart_request["y_column"]
        )

        # ==================================================
        # GENERATE CHART INSIGHTS
        # ==================================================

        insights = generate_chart_insights(
            df=df,
            chart_type=chart_request["chart_type"],
            x_column=chart_request["x_column"],
            y_column=chart_request["y_column"]
        )

        # ==================================================
        # RETURN CHART RESPONSE
        # ==================================================

        return {
            "success": True,
            "type": "chart",
            "chart": result,
            "statistics": statistics.get(
                "statistics",
                {}
            ),
            "insights": insights.get(
                "insights",
                []
            )
        }

    # ======================================================
    # NORMAL ANALYTICAL QUESTIONS
    # ======================================================

    print("NORMAL QUESTION")
    print("Trying Analytics Service...")

    analytical_result = analyze_question(
        df=df,
        question=question
    )

    print(
        "ANALYTICS RESULT:",
        analytical_result
    )

    # ------------------------------------------------------
    # If Analytics Service can answer directly
    # ------------------------------------------------------

    if analytical_result["success"]:

        return {
            "success": True,
            "type": "text",
            "response": analytical_result["answer"],
            "dataset_insights": dataset_insights.get(
                "insights",
                []
            )
        }

    # ======================================================
    # FALLBACK TO GROQ
    # ======================================================

    print(
        "Analytics Service could not answer."
    )

    print(
        "Sending question to Groq..."
    )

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

Do NOT generate a chart.

The chart request has already been handled
separately by the application.

For this request, return only a written answer.
"""

    result = ask_groq(prompt)

    # ======================================================
    # ADD AUTOMATIC DATASET INSIGHTS
    # ======================================================

    if isinstance(result, dict):

        result["dataset_insights"] = dataset_insights.get(
            "insights",
            []
        )

    # ======================================================
    # RETURN FINAL RESULT
    # ======================================================

    return result