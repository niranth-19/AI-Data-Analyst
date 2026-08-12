import json
import re

from app.services.ai_service import ask_groq


# ==========================================================
# CHECK WHETHER USER EXPLICITLY WANTS A CHART
# ==========================================================

def explicitly_requests_chart(question: str) -> bool:

    question_lower = question.lower().strip()

    # ======================================================
    # SPECIAL DATA VISUALIZATION REQUESTS
    # These are chart requests even though they don't contain
    # the words "chart", "graph", or "plot".
    # ======================================================

    special_chart_requests = [

        # Salary by department
        "show salary by department",
        "show salaries by department",
        "show salary department wise",
        "show salaries department wise",
        "show department wise salary",
        "show department-wise salary",
        "show departmentwise salary",
        "show salary per department",
        "show salary for each department",

        # Employees by department
        "show employees by department",
        "show employee by department",
        "show employees per department",
        "show employee per department",
        "show department distribution",
        "show department-wise employees",
        "show department wise employees",
        "show number of employees by department",

        # Gender
        "show employees by gender",
        "show employee by gender",
        "show gender distribution",
        "show gender wise employees",
        "show employees per gender"
    ]

    if any(
        phrase in question_lower
        for phrase in special_chart_requests
    ):
        return True

    # ======================================================
    # NORMAL EXPLICIT CHART WORDS
    # ======================================================

    chart_words = [

        # --------------------------------------------------
        # Explicit chart requests
        # --------------------------------------------------

        "show me a chart",
        "show a chart",
        "show chart",
        "show me the chart",
        "display a chart",
        "display the chart",
        "generate a chart",
        "create a chart",

        # --------------------------------------------------
        # Graph requests
        # --------------------------------------------------

        "show me a graph",
        "show a graph",
        "show graph",
        "show me the graph",
        "display a graph",
        "generate a graph",
        "create a graph",

        # --------------------------------------------------
        # Plot requests
        # --------------------------------------------------

        "plot",
        "plot the",
        "plot a",
        "plot of",
        "plot the data",

        # --------------------------------------------------
        # Visualization requests
        # --------------------------------------------------

        "visualize",
        "visualise",
        "visualization",
        "visualisation",
        "visualize the data",
        "visualise the data",

        # --------------------------------------------------
        # Distribution / histogram
        # --------------------------------------------------

        "distribution",
        "histogram",
        "frequency distribution",

        # --------------------------------------------------
        # Specific chart types
        # --------------------------------------------------

        "bar chart",
        "bar graph",
        "line chart",
        "line graph",
        "scatter plot",
        "scatter chart",
        "pie chart",
        "pie graph",
        "box plot",
        "box chart"
    ]

    return any(
        word in question_lower
        for word in chart_words
    )


# ==========================================================
# FIND COLUMN MENTIONED BY USER
# ==========================================================

def find_matching_column(question: str, columns: list):

    question_lower = question.lower()

    # ------------------------------------------------------
    # First try exact column names
    # ------------------------------------------------------

    for column in columns:

        column_text = str(column)
        column_lower = column_text.lower()

        if column_lower in question_lower:

            return column

    # ------------------------------------------------------
    # Common aliases
    # ------------------------------------------------------

    aliases = {
        "salary": [
            "salary",
            "salaries",
            "pay",
            "income"
        ],

        "age": [
            "age"
        ],

        "department": [
            "department",
            "departments",
            "dept"
        ],

        "gender": [
            "gender",
            "sex"
        ],

        "years of experience": [
            "years of experience",
            "experience",
            "years experience"
        ],

        "joining date": [
            "joining date",
            "join date",
            "date joined"
        ]
    }

    for column in columns:

        column_lower = str(column).lower()

        if column_lower in aliases:

            for alias in aliases[column_lower]:

                if alias in question_lower:

                    return column

    return None


# ==========================================================
# FIND COLUMN BY EXACT NAME
# ==========================================================

def find_column_by_name(columns: list, name: str):

    name_lower = name.lower()

    for column in columns:

        if str(column).lower() == name_lower:

            return column

    return None


# ==========================================================
# FIND COMMON NUMERIC COLUMN
# ==========================================================

def find_numeric_column(columns: list):

    numeric_words = [
        "salary",
        "age",
        "income",
        "price",
        "amount",
        "score",
        "marks",
        "revenue",
        "profit",
        "cost",
        "quantity",
        "experience",
        "years"
    ]

    for column in columns:

        column_lower = str(column).lower()

        if any(
            word in column_lower
            for word in numeric_words
        ):

            return column

    return None


# ==========================================================
# FIND CATEGORICAL COLUMN
# ==========================================================

def find_categorical_column(
    question: str,
    columns: list
):

    question_lower = question.lower()

    categorical_words = [
        "department",
        "gender",
        "category",
        "type",
        "location",
        "city",
        "country",
        "name",
        "job title",
        "role"
    ]

    # First use a column explicitly mentioned
    for column in columns:

        column_lower = str(column).lower()

        if column_lower in question_lower:

            if any(
                word in column_lower
                for word in categorical_words
            ):

                return column

    # Try common categorical columns
    for column in columns:

        column_lower = str(column).lower()

        if any(
            word in column_lower
            for word in categorical_words
        ):

            return column

    return None


# ==========================================================
# PARSE CHART REQUEST
# ==========================================================

def parse_chart_request(
    question: str,
    columns: list
):

    question_lower = question.lower().strip()

    print()
    print("==========================================")
    print("CHART PARSER DEBUG")
    print("QUESTION:", question)
    print("COLUMNS:", columns)
    print("==========================================")
    print()

    # ======================================================
    # NORMAL QUESTIONS MUST NEVER CREATE CHARTS
    # ======================================================

    if not explicitly_requests_chart(question):

        print("RESULT: NOT A CHART REQUEST")

        return {
            "chart_type": None,
            "x_column": None,
            "y_column": None
        }

    # ======================================================
    # FIND MATCHED COLUMN
    # ======================================================

    matched_column = find_matching_column(
        question,
        columns
    )

    # ======================================================
    # SPECIAL CASE 1
    # SALARY BY DEPARTMENT
    #
    # Examples:
    #
    # Show salary by department
    # Show salary department wise
    # Plot salary by department
    # Show department wise salary
    #
    # Result:
    # BAR
    # X = Department
    # Y = Salary
    # ======================================================

    salary_by_department = (
        "salary" in question_lower
        and "department" in question_lower
        and (
            "by department" in question_lower
            or "department wise" in question_lower
            or "department-wise" in question_lower
            or "departmentwise" in question_lower
            or "salary by department" in question_lower
            or "salary per department" in question_lower
            or "salary for each department" in question_lower
        )
    )

    if salary_by_department:

        department_column = find_column_by_name(
            columns,
            "department"
        )

        salary_column = find_column_by_name(
            columns,
            "salary"
        )

        if department_column and salary_column:

            print("RESULT: SALARY BY DEPARTMENT")
            print("X:", department_column)
            print("Y:", salary_column)

            return {
                "chart_type": "bar",
                "x_column": department_column,
                "y_column": salary_column
            }

    # ======================================================
    # SPECIAL CASE 2
    # EMPLOYEES BY DEPARTMENT
    #
    # Examples:
    #
    # Show employees by department
    # Show employee by department
    # Show department distribution
    # Plot employees by department
    #
    # Result:
    # BAR
    # X = Department
    # Y = None
    #
    # The chart generator will count employees.
    # ======================================================

    employee_department = (
        "department" in question_lower
        and (
            "employees by department" in question_lower
            or "employee by department" in question_lower
            or "employees per department" in question_lower
            or "employee per department" in question_lower
            or "department distribution" in question_lower
            or "department-wise employees" in question_lower
            or "department wise employees" in question_lower
            or "number of employees by department"
            in question_lower
        )
    )

    if employee_department:

        department_column = find_column_by_name(
            columns,
            "department"
        )

        if department_column:

            print("RESULT: EMPLOYEES BY DEPARTMENT")
            print("X:", department_column)
            print("Y: None")

            return {
                "chart_type": "bar",
                "x_column": department_column,
                "y_column": None
            }

    # ======================================================
    # SPECIAL CASE 3
    # GENDER DISTRIBUTION
    # ======================================================

    if (
        "gender" in question_lower
        and "distribution" in question_lower
    ):

        gender_column = find_column_by_name(
            columns,
            "gender"
        )

        if gender_column:

            print("RESULT: GENDER DISTRIBUTION")

            return {
                "chart_type": "bar",
                "x_column": gender_column,
                "y_column": None
            }

    # ======================================================
    # SPECIAL CASE 4
    # BOX PLOT
    # ======================================================

    if (
        "box plot" in question_lower
        or "boxplot" in question_lower
        or "box chart" in question_lower
    ):

        numeric_column = matched_column

        if numeric_column is None:

            numeric_column = find_numeric_column(
                columns
            )

        if numeric_column:

            print("RESULT: BOX PLOT")
            print("X:", numeric_column)

            return {
                "chart_type": "box",
                "x_column": numeric_column,
                "y_column": None
            }

    # ======================================================
    # SPECIAL CASE 5
    # HISTOGRAM / NUMERIC DISTRIBUTION
    # ======================================================

    distribution_words = [
        "distribution",
        "histogram",
        "frequency distribution"
    ]

    if any(
        word in question_lower
        for word in distribution_words
    ):

        # --------------------------------------------------
        # If user mentioned a column
        # --------------------------------------------------

        if matched_column:

            categorical_words = [
                "department",
                "gender",
                "name",
                "category",
                "type",
                "location",
                "city",
                "country"
            ]

            matched_lower = str(
                matched_column
            ).lower()

            # Categorical distribution = BAR
            if any(
                word in matched_lower
                for word in categorical_words
            ):

                print(
                    "RESULT: CATEGORICAL DISTRIBUTION"
                )

                return {
                    "chart_type": "bar",
                    "x_column": matched_column,
                    "y_column": None
                }

            # Numeric distribution = HISTOGRAM
            print("RESULT: HISTOGRAM")

            return {
                "chart_type": "histogram",
                "x_column": matched_column,
                "y_column": None
            }

        # --------------------------------------------------
        # No column mentioned
        # --------------------------------------------------

        numeric_column = find_numeric_column(
            columns
        )

        if numeric_column:

            print("RESULT: HISTOGRAM")
            print("COLUMN:", numeric_column)

            return {
                "chart_type": "histogram",
                "x_column": numeric_column,
                "y_column": None
            }

    # ======================================================
    # SPECIAL CASE 6
    # SALARY VERSUS AGE
    # ======================================================

    if (
        "salary" in question_lower
        and "age" in question_lower
        and (
            "versus" in question_lower
            or " vs " in question_lower
            or "against" in question_lower
        )
    ):

        age_column = find_column_by_name(
            columns,
            "age"
        )

        salary_column = find_column_by_name(
            columns,
            "salary"
        )

        if age_column and salary_column:

            print("RESULT: SALARY VS AGE")

            return {
                "chart_type": "scatter",
                "x_column": age_column,
                "y_column": salary_column
            }

    # ======================================================
    # ASK GROQ FOR OTHER EXPLICIT CHART REQUESTS
    # ======================================================

    prompt = f"""
You are a chart request parser for an AI Data Analyst.

The user has explicitly requested a chart, graph,
plot, visualization, histogram, distribution,
or similar visual.

Available dataset columns:
{columns}

User request:
{question}

Return ONLY valid JSON.

Use exactly:

{{
    "chart_type": "bar | line | scatter | histogram | pie | box",
    "x_column": "exact column name or null",
    "y_column": "exact column name or null"
}}

Rules:

1. Use ONLY exact column names from the dataset.

2. For histogram:
   x_column = numeric column
   y_column = null

3. For box plot:
   x_column = numeric column
   y_column = null

4. For bar chart:
   x_column = categorical column
   y_column = numeric column when comparing a numeric value.
   For category counts, y_column = null.

5. For pie chart:
   x_column = categorical column.
   y_column = null unless a numeric aggregation is clearly requested.

6. For line chart:
   x_column = date/time or ordered column.
   y_column = numeric column.

7. For scatter:
   x_column = numeric column.
   y_column = numeric column.

8. Department distribution means:
   bar chart,
   x_column = Department,
   y_column = null.

9. Employees by department means:
   bar chart,
   x_column = Department,
   y_column = null.

10. Salary by department means:
    bar chart,
    x_column = Department,
    y_column = Salary.

11. Do not create charts for normal analytical questions.

12. Return ONLY JSON.
"""

    result = ask_groq(prompt)

    # ======================================================
    # GROQ FAILED
    # ======================================================

    if not result["success"]:

        print("Groq chart parser failed.")

        return {
            "chart_type": None,
            "x_column": None,
            "y_column": None
        }

    # ======================================================
    # PARSE GROQ RESPONSE
    # ======================================================

    try:

        response_text = result["response"].strip()

        # --------------------------------------------------
        # Remove markdown code fences
        # --------------------------------------------------

        response_text = re.sub(
            r"```json\s*|\s*```",
            "",
            response_text,
            flags=re.IGNORECASE
        ).strip()

        parsed = json.loads(
            response_text
        )

        # --------------------------------------------------
        # Chart type
        # --------------------------------------------------

        chart_type = parsed.get(
            "chart_type"
        )

        if chart_type == "null":
            chart_type = None

        if isinstance(
            chart_type,
            str
        ):

            chart_type = (
                chart_type
                .lower()
                .strip()
            )

        valid_chart_types = [
            "bar",
            "line",
            "scatter",
            "histogram",
            "pie",
            "box"
        ]

        if chart_type not in valid_chart_types:

            chart_type = None

        # --------------------------------------------------
        # Columns
        # --------------------------------------------------

        x_column = parsed.get(
            "x_column"
        )

        y_column = parsed.get(
            "y_column"
        )

        if x_column == "null":
            x_column = None

        if y_column == "null":
            y_column = None

        # --------------------------------------------------
        # Validate X
        # --------------------------------------------------

        if x_column is not None:

            if x_column not in columns:

                x_column = None

        # --------------------------------------------------
        # Validate Y
        # --------------------------------------------------

        if y_column is not None:

            if y_column not in columns:

                y_column = None

        # ==================================================
        # FINAL SAFETY:
        # SALARY BY DEPARTMENT
        # ==================================================

        if salary_by_department:

            department_column = find_column_by_name(
                columns,
                "department"
            )

            salary_column = find_column_by_name(
                columns,
                "salary"
            )

            if department_column and salary_column:

                chart_type = "bar"
                x_column = department_column
                y_column = salary_column

        # ==================================================
        # FINAL SAFETY:
        # EMPLOYEES BY DEPARTMENT
        # ==================================================

        if employee_department:

            department_column = find_column_by_name(
                columns,
                "department"
            )

            if department_column:

                chart_type = "bar"
                x_column = department_column
                y_column = None

        # ==================================================
        # FINAL SAFETY:
        # DEPARTMENT DISTRIBUTION
        # ==================================================

        if (
            "department" in question_lower
            and "distribution" in question_lower
        ):

            department_column = find_column_by_name(
                columns,
                "department"
            )

            if department_column:

                chart_type = "bar"
                x_column = department_column
                y_column = None

        # ==================================================
        # FINAL SAFETY:
        # GENDER DISTRIBUTION
        # ==================================================

        if (
            "gender" in question_lower
            and "distribution" in question_lower
        ):

            gender_column = find_column_by_name(
                columns,
                "gender"
            )

            if gender_column:

                chart_type = "bar"
                x_column = gender_column
                y_column = None

        # ==================================================
        # HISTOGRAM SAFETY
        # ==================================================

        if chart_type == "histogram":

            if x_column is None:

                if matched_column:

                    x_column = matched_column

                else:

                    x_column = find_numeric_column(
                        columns
                    )

            y_column = None

        # ==================================================
        # BOX SAFETY
        # ==================================================

        if chart_type == "box":

            if x_column is None:

                x_column = find_numeric_column(
                    columns
                )

            y_column = None

        # ==================================================
        # FINAL RESULT
        # ==================================================

        print()
        print("FINAL CHART RESULT")
        print("chart_type:", chart_type)
        print("x_column:", x_column)
        print("y_column:", y_column)
        print()

        return {
            "chart_type": chart_type,
            "x_column": x_column,
            "y_column": y_column
        }

    except Exception as e:

        print(
            "Chart parser error:",
            e
        )

        return {
            "chart_type": None,
            "x_column": None,
            "y_column": None
        }