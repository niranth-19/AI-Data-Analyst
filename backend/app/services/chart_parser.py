import json

from app.services.ai_service import ask_groq


def parse_chart_request(question: str, columns: list):

    prompt = f"""
You are an AI assistant.

Available dataset columns:
{columns}

Read the user's request and return ONLY valid JSON.

Format:

{{
    "chart_type": "bar | line | scatter | histogram | pie | box | null",
    "x_column": "column name or null",
    "y_column": "column name or null"
}}

User Request:
{question}
"""

    result = ask_groq(prompt)

    if not result["success"]:
        return {
            "chart_type": None,
            "x_column": None,
            "y_column": None
        }

    try:
        return json.loads(result["response"])

    except Exception:

        return {
            "chart_type": None,
            "x_column": None,
            "y_column": None
        }