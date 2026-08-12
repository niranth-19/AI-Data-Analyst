import pandas as pd


# ==========================================================
# NORMAL ANALYTICAL QUESTIONS
# ==========================================================

def analyze_question(
    df: pd.DataFrame,
    question: str
):

    question_lower = question.lower().strip()

    # ======================================================
    # FIND COMMON COLUMNS
    # ======================================================

    salary_column = find_column(
        df,
        [
            "salary",
            "income",
            "pay"
        ]
    )

    age_column = find_column(
        df,
        [
            "age"
        ]
    )

    department_column = find_column(
        df,
        [
            "department",
            "dept"
        ]
    )

    gender_column = find_column(
        df,
        [
            "gender",
            "sex"
        ]
    )

    # ======================================================
    # TOTAL EMPLOYEES / ROW COUNT
    # ======================================================

    if (
        "how many employees" in question_lower
        or "how many employee" in question_lower
        or "number of employees" in question_lower
        or "total employees" in question_lower
        or "total employee" in question_lower
        or "employee count" in question_lower
        or "count of employees" in question_lower
    ):

        return success(
            f"There are {len(df)} employees in the dataset."
        )

    # ======================================================
    # TOTAL SALARY
    # ======================================================

    if (
        salary_column
        and (
            "total salary" in question_lower
            or "sum of salary" in question_lower
            or "total salaries" in question_lower
            or "sum of salaries" in question_lower
            or "total payroll" in question_lower
        )
    ):

        values = numeric_values(
            df,
            salary_column
        )

        if not values.empty:

            total = values.sum()

            return success(
                f"The total salary is {total:,.2f}."
            )

    # ======================================================
    # AVERAGE SALARY
    # ======================================================

    if (
        salary_column
        and (
            "average salary" in question_lower
            or "mean salary" in question_lower
            or "avg salary" in question_lower
            or "average salaries" in question_lower
        )
    ):

        values = numeric_values(
            df,
            salary_column
        )

        if not values.empty:

            average = values.mean()

            return success(
                f"The average salary is {average:,.2f}."
            )

    # ======================================================
    # HIGHEST SALARY
    # ======================================================

    if (
        salary_column
        and (
            "highest salary" in question_lower
            or "maximum salary" in question_lower
            or "max salary" in question_lower
            or "highest pay" in question_lower
            or "maximum pay" in question_lower
        )
    ):

        values = numeric_values(
            df,
            salary_column
        )

        if not values.empty:

            maximum = values.max()

            return success(
                f"The highest salary is {maximum:,.2f}."
            )

    # ======================================================
    # LOWEST SALARY
    # ======================================================

    if (
        salary_column
        and (
            "lowest salary" in question_lower
            or "minimum salary" in question_lower
            or "min salary" in question_lower
            or "lowest pay" in question_lower
            or "minimum pay" in question_lower
        )
    ):

        values = numeric_values(
            df,
            salary_column
        )

        if not values.empty:

            minimum = values.min()

            return success(
                f"The lowest salary is {minimum:,.2f}."
            )

    # ======================================================
    # AVERAGE AGE
    # ======================================================

    if (
        age_column
        and (
            "average age" in question_lower
            or "mean age" in question_lower
            or "avg age" in question_lower
        )
    ):

        values = numeric_values(
            df,
            age_column
        )

        if not values.empty:

            average = values.mean()

            return success(
                f"The average age is {average:,.2f} years."
            )

    # ======================================================
    # HIGHEST AGE
    # ======================================================

    if (
        age_column
        and (
            "highest age" in question_lower
            or "maximum age" in question_lower
            or "oldest employee" in question_lower
            or "oldest person" in question_lower
        )
    ):

        values = numeric_values(
            df,
            age_column
        )

        if not values.empty:

            maximum = values.max()

            return success(
                f"The highest age is {maximum:,.0f} years."
            )

    # ======================================================
    # LOWEST AGE
    # ======================================================

    if (
        age_column
        and (
            "lowest age" in question_lower
            or "minimum age" in question_lower
            or "youngest employee" in question_lower
            or "youngest person" in question_lower
        )
    ):

        values = numeric_values(
            df,
            age_column
        )

        if not values.empty:

            minimum = values.min()

            return success(
                f"The lowest age is {minimum:,.0f} years."
            )

    # ======================================================
    # NUMBER OF DEPARTMENTS
    # ======================================================

    if (
        department_column
        and (
            "how many departments" in question_lower
            or "number of departments" in question_lower
            or "total departments" in question_lower
        )
    ):

        count = (
            df[department_column]
            .dropna()
            .nunique()
        )

        return success(
            f"There are {count} departments in the dataset."
        )

    # ======================================================
    # HIGHEST SALARY DEPARTMENT
    # ======================================================

    if (
        salary_column
        and department_column
        and (
            "which department has the highest salary"
            in question_lower
            or "department with the highest salary"
            in question_lower
            or "highest salary department"
            in question_lower
            or "department has the highest pay"
            in question_lower
        )
    ):

        data = df[
            [department_column, salary_column]
        ].copy()

        data[salary_column] = pd.to_numeric(
            data[salary_column],
            errors="coerce"
        )

        data = data.dropna(
            subset=[
                department_column,
                salary_column
            ]
        )

        if not data.empty:

            grouped = (
                data
                .groupby(department_column)[salary_column]
                .mean()
                .sort_values(
                    ascending=False
                )
            )

            highest_department = grouped.index[0]
            highest_salary = grouped.iloc[0]

            return success(
                f"{highest_department} has the highest "
                f"average salary of {highest_salary:,.2f}."
            )

    # ======================================================
    # LOWEST SALARY DEPARTMENT
    # ======================================================

    if (
        salary_column
        and department_column
        and (
            "which department has the lowest salary"
            in question_lower
            or "department with the lowest salary"
            in question_lower
            or "lowest salary department"
            in question_lower
            or "department has the lowest pay"
            in question_lower
        )
    ):

        data = df[
            [department_column, salary_column]
        ].copy()

        data[salary_column] = pd.to_numeric(
            data[salary_column],
            errors="coerce"
        )

        data = data.dropna(
            subset=[
                department_column,
                salary_column
            ]
        )

        if not data.empty:

            grouped = (
                data
                .groupby(department_column)[salary_column]
                .mean()
                .sort_values(
                    ascending=True
                )
            )

            lowest_department = grouped.index[0]
            lowest_salary = grouped.iloc[0]

            return success(
                f"{lowest_department} has the lowest "
                f"average salary of {lowest_salary:,.2f}."
            )

    # ======================================================
    # AVERAGE SALARY BY DEPARTMENT
    # ======================================================

    if (
        salary_column
        and department_column
        and (
            "average salary by department"
            in question_lower
            or "average salary per department"
            in question_lower
            or "department wise average salary"
            in question_lower
            or "department-wise average salary"
            in question_lower
        )
    ):

        data = df[
            [department_column, salary_column]
        ].copy()

        data[salary_column] = pd.to_numeric(
            data[salary_column],
            errors="coerce"
        )

        data = data.dropna(
            subset=[
                department_column,
                salary_column
            ]
        )

        if not data.empty:

            grouped = (
                data
                .groupby(department_column)[salary_column]
                .mean()
                .sort_values(
                    ascending=False
                )
            )

            result = []

            for department, salary in grouped.items():

                result.append(
                    f"{department}: {salary:,.2f}"
                )

            return success(
                "Average salary by department:\n"
                + "\n".join(result)
            )

    # ======================================================
    # EMPLOYEES BY DEPARTMENT
    # ======================================================

    if (
        department_column
        and (
            "employees by department"
            in question_lower
            or "employee by department"
            in question_lower
            or "employee count by department"
            in question_lower
            or "number of employees by department"
            in question_lower
            or "employees per department"
            in question_lower
            or "employee per department"
            in question_lower
            or "department wise employees"
            in question_lower
            or "department-wise employees"
            in question_lower
        )
    ):

        counts = (
            df[department_column]
            .dropna()
            .value_counts()
        )

        if not counts.empty:

            result = []

            for department, count in counts.items():

                result.append(
                    f"{department}: {count} employees"
                )

            return success(
                "Employee count by department:\n"
                + "\n".join(result)
            )

    # ======================================================
    # EMPLOYEES IN A SPECIFIC DEPARTMENT
    # ======================================================

    if department_column:

        for department in (
            df[department_column]
            .dropna()
            .unique()
        ):

            department_name = str(
                department
            )

            department_lower = (
                department_name.lower()
            )

            if (
                department_lower in question_lower
                and (
                    "how many" in question_lower
                    or "number of" in question_lower
                    or "count" in question_lower
                )
                and (
                    "employee" in question_lower
                    or "employees" in question_lower
                    or "people" in question_lower
                )
            ):

                count = (
                    df[
                        df[department_column]
                        == department
                    ]
                    .shape[0]
                )

                return success(
                    f"There are {count} employees "
                    f"in the {department_name} department."
                )

    # ======================================================
    # AVERAGE SALARY IN A SPECIFIC DEPARTMENT
    # ======================================================

    if salary_column and department_column:

        for department in (
            df[department_column]
            .dropna()
            .unique()
        ):

            department_name = str(
                department
            )

            department_lower = (
                department_name.lower()
            )

            if (
                department_lower in question_lower
                and (
                    "average salary"
                    in question_lower
                    or "mean salary"
                    in question_lower
                    or "avg salary"
                    in question_lower
                )
            ):

                department_data = df[
                    df[department_column]
                    == department
                ]

                values = numeric_values(
                    department_data,
                    salary_column
                )

                if not values.empty:

                    average = values.mean()

                    return success(
                        f"The average salary in the "
                        f"{department_name} department is "
                        f"{average:,.2f}."
                    )

    # ======================================================
    # MEDIAN SALARY
    # ======================================================

    if (
        salary_column
        and (
            "median salary" in question_lower
            or "middle salary" in question_lower
        )
    ):

        values = numeric_values(
            df,
            salary_column
        )

        if not values.empty:

            median = values.median()

            return success(
                f"The median salary is {median:,.2f}."
            )

    # ======================================================
    # MEDIAN AGE
    # ======================================================

    if (
        age_column
        and (
            "median age" in question_lower
        )
    ):

        values = numeric_values(
            df,
            age_column
        )

        if not values.empty:

            median = values.median()

            return success(
                f"The median age is {median:,.2f} years."
            )

    # ======================================================
    # SALARY RANGE
    # ======================================================

    if (
        salary_column
        and (
            "salary range" in question_lower
            or "range of salary" in question_lower
            or "salary difference" in question_lower
        )
    ):

        values = numeric_values(
            df,
            salary_column
        )

        if not values.empty:

            minimum = values.min()
            maximum = values.max()
            difference = maximum - minimum

            return success(
                f"The salary ranges from "
                f"{minimum:,.2f} to {maximum:,.2f}. "
                f"The difference is {difference:,.2f}."
            )

    # ======================================================
    # GENDER COUNT
    # ======================================================

    if (
        gender_column
        and (
            "gender count" in question_lower
            or "count by gender" in question_lower
            or "number by gender" in question_lower
        )
    ):

        counts = (
            df[gender_column]
            .dropna()
            .value_counts()
        )

        if not counts.empty:

            result = []

            for gender, count in counts.items():

                result.append(
                    f"{gender}: {count}"
                )

            return success(
                "Gender count:\n"
                + "\n".join(result)
            )

    # ======================================================
    # UNIQUE VALUES IN A COLUMN
    # ======================================================

    if (
        department_column
        and (
            "different departments" in question_lower
            or "unique departments" in question_lower
        )
    ):

        departments = (
            df[department_column]
            .dropna()
            .unique()
        )

        names = [
            str(value)
            for value in departments
        ]

        return success(
            "Departments are:\n"
            + "\n".join(names)
        )

    # ======================================================
    # NO MATCH
    # ======================================================

    return {
        "success": False,
        "answer": None
    }


# ==========================================================
# SUCCESS RESPONSE
# ==========================================================

def success(answer: str):

    return {
        "success": True,
        "answer": answer
    }


# ==========================================================
# FIND COLUMN
# ==========================================================

def find_column(
    df: pd.DataFrame,
    possible_names: list
):

    for column in df.columns:

        column_lower = (
            str(column)
            .lower()
            .strip()
        )

        for name in possible_names:

            if column_lower == name.lower():

                return column

    return None


# ==========================================================
# CONVERT COLUMN TO NUMERIC
# ==========================================================

def numeric_values(
    df: pd.DataFrame,
    column
):

    return pd.to_numeric(
        df[column],
        errors="coerce"
    ).dropna()