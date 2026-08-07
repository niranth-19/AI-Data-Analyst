import os
import uuid
from datetime import datetime

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image
)

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

REPORT_FOLDER = "app/reports"

os.makedirs(REPORT_FOLDER, exist_ok=True)


def generate_report(
    dataset_summary,
    data_quality,
    ai_summary,
    chart_path=None
):

    report_id = str(uuid.uuid4())

    filename = f"{report_id}.pdf"

    filepath = os.path.join(REPORT_FOLDER, filename)

    document = SimpleDocTemplate(filepath)

    styles = getSampleStyleSheet()

    story = []

    # ==================================================
    # Title
    # ==================================================

    story.append(
        Paragraph(
            "AI Data Analysis Report",
            styles["Title"]
        )
    )

    story.append(
        Paragraph(
            f"Generated on: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 20))

    # ==================================================
    # Dataset Summary
    # ==================================================

    story.append(
        Paragraph(
            "Dataset Summary",
            styles["Heading2"]
        )
    )

    dataset_table = [
        ["Property", "Value"],
        ["Rows", str(dataset_summary["rows"])],
        ["Columns", ", ".join(dataset_summary["columns"])]
    ]

    table = Table(dataset_table)

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ("BACKGROUND", (0, 1), (-1, -1), colors.beige),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
        ])
    )

    story.append(table)

    story.append(Spacer(1, 20))

    # ==================================================
    # Missing Values
    # ==================================================

    story.append(
        Paragraph(
            "Missing Values",
            styles["Heading2"]
        )
    )

    missing_table = [["Column", "Missing Values"]]

    for column, value in data_quality["missing_values"].items():

        missing_table.append([
            column,
            str(value)
        ])

    table = Table(missing_table)

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ("BACKGROUND", (0, 1), (-1, -1), colors.whitesmoke),
        ])
    )

    story.append(table)

    story.append(Spacer(1, 20))

    # ==================================================
    # AI Generated Summary
    # ==================================================

    story.append(
        Paragraph(
            "AI Generated Summary",
            styles["Heading2"]
        )
    )

    story.append(Spacer(1, 10))

    lines = ai_summary.split("\n")

    for line in lines:

        line = line.strip()

        if not line:
            story.append(Spacer(1, 8))
            continue

        if line.lower() in [
            "professional summary",
            "key findings",
            "conclusion"
        ]:

            story.append(
                Paragraph(
                    f"<b>{line}</b>",
                    styles["Heading3"]
                )
            )

        elif line.startswith(("1.", "2.", "3.", "4.", "5.")):

            story.append(
                Paragraph(
                    f"<b>{line}</b>",
                    styles["BodyText"]
                )
            )

        elif line.startswith("-"):

            story.append(
                Paragraph(
                    f"• {line[1:].strip()}",
                    styles["BodyText"]
                )
            )

        else:

            story.append(
                Paragraph(
                    line,
                    styles["BodyText"]
                )
            )

    story.append(Spacer(1, 20))

    # ==================================================
    # Outlier Detection
    # ==================================================

    story.append(
        Paragraph(
            "Outlier Detection",
            styles["Heading2"]
        )
    )

    quality_table = [["Column", "Outlier Count"]]

    for column, details in data_quality["unusual_records"].items():

        quality_table.append([
            column,
            str(details["outlier_count"])
        ])

    table = Table(quality_table)

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.darkgreen),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ("BACKGROUND", (0, 1), (-1, -1), colors.beige),
        ])
    )

    story.append(table)

    story.append(Spacer(1, 20))

    # ==================================================
    # Generated Chart
    # ==================================================

    if chart_path is not None and os.path.exists(chart_path):

        story.append(
            Paragraph(
                "Generated Chart",
                styles["Heading2"]
            )
        )

        story.append(Spacer(1, 10))

        story.append(
            Image(
                chart_path,
                width=400,
                height=250
            )
        )

        story.append(Spacer(1, 20))

    # ==================================================
    # Build PDF
    # ==================================================

    document.build(story)

    return {
        "success": True,
        "report_id": report_id,
        "file_name": filename,
        "file_path": filepath
    }