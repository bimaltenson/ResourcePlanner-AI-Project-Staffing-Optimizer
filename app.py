
import os
import json
import uuid
import sqlite3
import re
from datetime import datetime, date
from zoneinfo import ZoneInfo

import streamlit as st
import pandas as pd
import plotly.express as px

from dotenv import load_dotenv
from google import genai


# ============================================================
# 1. CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="ResourcePlanner",
    page_icon="📊",
    layout="wide"
)

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
DB_FILE = "resourceplanner.db"


# ============================================================
# 2. DATABASE FUNCTIONS
# ============================================================

def get_connection():
    return sqlite3.connect(DB_FILE)


def initialize_database():

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                employee TEXT PRIMARY KEY,
                skills TEXT NOT NULL,
                assigned_hours INTEGER NOT NULL,
                available_hours INTEGER NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS staffing_requests (
                request_id TEXT PRIMARY KEY,
                submitted_at TEXT NOT NULL,
                request_data TEXT NOT NULL,
                ai_result TEXT,
                status TEXT NOT NULL DEFAULT 'Pending'
            )
        """)

        employee_count = conn.execute(
            "SELECT COUNT(*) FROM employees"
        ).fetchone()[0]

        if employee_count == 0:

            initial_employees = [
                ("John", ["Python", "SQL", "Data Analysis"], 15, 20),
                ("Sarah", ["Python", "Machine Learning", "Data Analysis"], 12, 20),
                ("David", ["SQL", "Database Management"], 10, 18),
                ("Emma", ["Python", "SQL", "Data Analysis", "Excel"], 8, 20),
                ("Michael", ["SQL", "Python", "Data Visualization"], 12, 20),
                ("Olivia", ["Python", "SQL", "Machine Learning"], 5, 20),
                ("James", ["Python", "Machine Learning", "Data Analysis"], 6, 20),
                ("Sophia", ["SQL", "Python", "Machine Learning"], 4, 20),
                ("Daniel", ["Python", "SQL", "Data Analysis"], 8, 20),
                ("Noah", ["Python", "SQL", "Machine Learning", "Excel"], 3, 20)
            ]

            for employee in initial_employees:

                conn.execute(
                    """
                    INSERT INTO employees
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        employee[0],
                        json.dumps(employee[1]),
                        employee[2],
                        employee[3]
                    )
                )


def load_employees():

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT employee, skills, assigned_hours, available_hours
            FROM employees
            ORDER BY employee
        """).fetchall()

    data = []

    for row in rows:

        data.append({
            "Employee": row[0],
            "Skills": json.loads(row[1]),
            "Assigned Hours": row[2],
            "Available Hours": row[3]
        })

    return pd.DataFrame(
        data,
        columns=[
            "Employee",
            "Skills",
            "Assigned Hours",
            "Available Hours"
        ]
    )


def add_employee_to_database(
    name,
    skills,
    assigned_hours,
    available_hours
):

    with get_connection() as conn:

        conn.execute(
            """
            INSERT INTO employees
            (employee, skills, assigned_hours, available_hours)
            VALUES (?, ?, ?, ?)
            """,
            (
                name,
                json.dumps(skills),
                assigned_hours,
                available_hours
            )
        )


def update_employee_in_database(
    original_name,
    new_name,
    skills,
    assigned_hours,
    available_hours
):

    with get_connection() as conn:

        conn.execute(
            """
            UPDATE employees
            SET employee = ?,
                skills = ?,
                assigned_hours = ?,
                available_hours = ?
            WHERE employee = ?
            """,
            (
                new_name,
                json.dumps(skills),
                assigned_hours,
                available_hours,
                original_name
            )
        )


def delete_employee_from_database(name):

    with get_connection() as conn:

        conn.execute(
            "DELETE FROM employees WHERE employee = ?",
            (name,)
        )


# ============================================================
# 3. STAFFING REQUEST DATABASE FUNCTIONS
# ============================================================

def load_request_history():

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT request_id, submitted_at,
                   request_data, ai_result, status
            FROM staffing_requests
            ORDER BY submitted_at DESC
        """).fetchall()

    history = []

    for row in rows:

        history.append({
            "request_id": row[0],
            "submitted_at": row[1],
            "request": json.loads(row[2]),
            "ai_result": (
                json.loads(row[3]) if row[3] else None
            ),
            "status": row[4]
        })

    return history


def save_request_to_database(record):

    with get_connection() as conn:

        conn.execute(
            """
            INSERT INTO staffing_requests
            (request_id, submitted_at, request_data, ai_result, status)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                record["request_id"],
                record["submitted_at"],
                json.dumps(record["request"]),
                (
                    json.dumps(record["ai_result"])
                    if record.get("ai_result") is not None
                    else None
                ),
                record.get("status", "Pending")
            )
        )


def update_request_in_database(record):

    with get_connection() as conn:

        conn.execute(
            """
            UPDATE staffing_requests
            SET request_data = ?,
                ai_result = ?,
                status = ?
            WHERE request_id = ?
            """,
            (
                json.dumps(record["request"]),
                (
                    json.dumps(record["ai_result"])
                    if record.get("ai_result") is not None
                    else None
                ),
                record.get("status", "Pending"),
                record["request_id"]
            )
        )


# ============================================================
# 4. EMPLOYEE CALCULATIONS
# ============================================================

def update_employee_calculations(data):

    data = data.copy()

    if data.empty:

        data["Remaining Hours"] = pd.Series(dtype=int)
        data["Workload (%)"] = pd.Series(dtype=float)

        return data

    data["Remaining Hours"] = (
        data["Available Hours"] - data["Assigned Hours"]
    )

    data["Workload (%)"] = (
        data["Assigned Hours"]
        / data["Available Hours"]
        * 100
    )

    return data


# ============================================================
# 5. INITIALIZE DATABASE AND SESSION STATE
# ============================================================

initialize_database()

if "submitted_request" not in st.session_state:
    st.session_state.submitted_request = None

if "ai_result" not in st.session_state:
    st.session_state.ai_result = None

if "current_request_id" not in st.session_state:
    st.session_state.current_request_id = None

employees = update_employee_calculations(
    load_employees()
)

st.session_state.employees = employees


# ============================================================
# 6. PROJECT DATA
# ============================================================

projects = pd.DataFrame({
    "Project": ["Alpha", "Beta", "Gamma"],
    "Status": ["In Progress", "In Progress", "Planning"]
})


# ============================================================
# 7. PAGE HEADER
# ============================================================

st.title("📊 ResourcePlanner")
st.subheader("AI Project Staffing Optimizer")
st.caption(f"Validation build: 31-Dec-2026 | Running file: {os.path.abspath(__file__)}")

st.write(
    "Manage employees, monitor resource utilization "
    "and optimize project staffing."
)


# ============================================================
# 8. IMPROVED DASHBOARD
# ============================================================

st.divider()
st.header("📈 Dashboard Overview")

employees = update_employee_calculations(
    load_employees()
)

total_employees = len(employees)

total_assigned_hours = int(
    employees["Assigned Hours"].sum()
)

total_available_hours = int(
    employees["Available Hours"].sum()
)

total_remaining_hours = int(
    employees["Remaining Hours"].sum()
)

average_workload = (
    round(employees["Workload (%)"].mean(), 1)
    if not employees.empty
    else 0
)

high_workload_count = (
    int((employees["Workload (%)"] > 80).sum())
    if not employees.empty
    else 0
)

# Main dashboard metrics

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Employees",
    total_employees
)

col2.metric(
    "Assigned Hours",
    total_assigned_hours
)

col3.metric(
    "Remaining Hours",
    total_remaining_hours
)

col4.metric(
    "Average Workload",
    f"{average_workload}%"
)

st.divider()

# Additional resource metrics

st.subheader("Resource Capacity")

capacity_col1, capacity_col2, capacity_col3 = st.columns(3)

capacity_col1.metric(
    "Total Capacity",
    f"{total_available_hours} hours"
)

capacity_col2.metric(
    "Available Capacity",
    f"{total_remaining_hours} hours"
)

capacity_col3.metric(
    "Employees Above 80% Workload",
    high_workload_count
)

# Resource utilization progress

if total_available_hours > 0:

    utilization = (
        total_assigned_hours / total_available_hours
    )

    st.write("**Overall Resource Utilization**")

    st.progress(
        min(max(utilization, 0.0), 1.0),
        text=f"{utilization * 100:.1f}% of total capacity assigned"
    )

# Workload alerts

st.divider()
st.subheader("⚠️ Workload Alerts")

if employees.empty:

    st.info("No employee records available.")

else:

    overloaded = employees[
        employees["Workload (%)"] > 80
    ]

    if overloaded.empty:

        st.success(
            "No employees currently have workload above 80%."
        )

    else:

        st.warning(
            f"{len(overloaded)} employee(s) have workload above 80%."
        )

        alert_display = overloaded[
            [
                "Employee",
                "Assigned Hours",
                "Available Hours",
                "Remaining Hours",
                "Workload (%)"
            ]
        ].copy()

        alert_display["Workload (%)"] = (
            alert_display["Workload (%)"].round(1)
        )

        st.dataframe(
            alert_display,
            width="stretch",
            hide_index=True
        )

# Employee workload chart

st.divider()
st.subheader("Employee Workload Distribution")

if not employees.empty:

    workload_chart = px.bar(
        employees.sort_values(
            "Workload (%)",
            ascending=False
        ),
        x="Employee",
        y="Workload (%)",
        color="Workload (%)",
        color_continuous_scale="RdYlGn_r",
        range_y=[0, 100],
        text_auto=".1f",
        title="Workload Percentage by Employee"
    )

    workload_chart.update_layout(
        xaxis_title="Employee",
        yaxis_title="Workload (%)",
        coloraxis_showscale=False
    )

    st.plotly_chart(
        workload_chart,
        width="stretch"
    )

# Assigned and remaining hours comparison

st.subheader("Employee Capacity Comparison")

if not employees.empty:

    capacity_data = employees[
        [
            "Employee",
            "Assigned Hours",
            "Remaining Hours"
        ]
    ].melt(
        id_vars="Employee",
        var_name="Hour Type",
        value_name="Hours"
    )

    capacity_chart = px.bar(
        capacity_data,
        x="Employee",
        y="Hours",
        color="Hour Type",
        barmode="stack",
        title="Assigned Hours vs Remaining Hours"
    )

    st.plotly_chart(
        capacity_chart,
        width="stretch"
    )

# Skill distribution

st.divider()
st.subheader("Employee Skill Distribution")

if not employees.empty:

    skill_records = []

    for _, employee in employees.iterrows():

        for skill in employee["Skills"]:

            skill_records.append({
                "Skill": skill,
                "Employee": employee["Employee"]
            })

    if skill_records:

        skill_df = pd.DataFrame(skill_records)

        skill_counts = (
            skill_df.groupby("Skill")
            .size()
            .reset_index(name="Employees")
            .sort_values(
                "Employees",
                ascending=False
            )
        )

        skill_chart = px.bar(
            skill_counts,
            x="Skill",
            y="Employees",
            text="Employees",
            title="Number of Employees per Skill"
        )

        st.plotly_chart(
            skill_chart,
            width="stretch"
        )

        st.dataframe(
            skill_counts,
            width="stretch",
            hide_index=True
        )

    else:

        st.info("No employee skills have been recorded.")

# Full employee details

st.divider()
st.subheader("Employee Details")

if not employees.empty:

    employee_display = employees.copy()

    employee_display["Skills"] = (
        employee_display["Skills"].apply(
            lambda skills: ", ".join(skills)
        )
    )

    employee_display["Workload (%)"] = (
        employee_display["Workload (%)"].round(1)
    )

    st.dataframe(
        employee_display,
        width="stretch",
        hide_index=True
    )


# ============================================================
# 9. EMPLOYEE MANAGEMENT
# ============================================================

st.divider()
st.header("Employee Management")

st.write(
    "Add new employees, edit employee information "
    "or remove employees from the database."
)

tab_add, tab_edit, tab_delete = st.tabs([
    "➕ Add Employee",
    "✏️ Edit Employee",
    "🗑️ Delete Employee"
])


# ------------------------------------------------------------
# 9A. ADD EMPLOYEE
# ------------------------------------------------------------

with tab_add:

    st.subheader("Add New Employee")

    with st.form("add_employee_form"):

        new_name = st.text_input("Employee Name")

        new_skills = st.text_input(
            "Employee Skills",
            placeholder="Python, SQL, Power BI"
        )

        col1, col2 = st.columns(2)

        with col1:

            new_assigned_hours = st.number_input(
                "Assigned Hours",
                min_value=0,
                max_value=200,
                value=0
            )

        with col2:

            new_available_hours = st.number_input(
                "Available Hours",
                min_value=1,
                max_value=200,
                value=20
            )

        add_button = st.form_submit_button(
            "Add Employee",
            type="primary"
        )

        if add_button:

            skill_list = [
                skill.strip()
                for skill in new_skills.split(",")
                if skill.strip()
            ]

            if not new_name.strip():

                st.error("Please enter an employee name.")

            elif not skill_list:

                st.error("Please enter at least one skill.")

            elif new_assigned_hours > new_available_hours:

                st.error(
                    "Assigned hours cannot exceed available hours."
                )

            elif new_name.strip().lower() in [
                name.lower()
                for name in employees["Employee"].tolist()
            ]:

                st.error("Employee already exists.")

            else:

                try:

                    add_employee_to_database(
                        new_name.strip(),
                        skill_list,
                        int(new_assigned_hours),
                        int(new_available_hours)
                    )

                    st.success(
                        f"{new_name.strip()} added successfully!"
                    )

                    st.rerun()

                except sqlite3.Error as error:

                    st.error(f"Database error: {error}")


# ------------------------------------------------------------
# 9B. EDIT EMPLOYEE
# ------------------------------------------------------------

with tab_edit:

    st.subheader("Edit Employee Information")

    edit_employees = load_employees()

    if edit_employees.empty:

        st.info("No employees available to edit.")

    else:

        employee_names = edit_employees["Employee"].tolist()

        selected_edit_name = st.selectbox(
            "Select Employee",
            employee_names,
            key="edit_employee_selection"
        )

        selected_employee = edit_employees[
            edit_employees["Employee"] == selected_edit_name
        ].iloc[0]

        with st.form("edit_employee_form"):

            edited_name = st.text_input(
                "Employee Name",
                value=selected_employee["Employee"]
            )

            edited_skills = st.text_input(
                "Skills",
                value=", ".join(selected_employee["Skills"])
            )

            col1, col2 = st.columns(2)

            with col1:

                edited_assigned_hours = st.number_input(
                    "Assigned Hours",
                    min_value=0,
                    max_value=200,
                    value=int(selected_employee["Assigned Hours"])
                )

            with col2:

                edited_available_hours = st.number_input(
                    "Available Hours",
                    min_value=1,
                    max_value=200,
                    value=int(selected_employee["Available Hours"])
                )

            edit_button = st.form_submit_button(
                "Save Employee Changes",
                type="primary"
            )

            if edit_button:

                skill_list = [
                    skill.strip()
                    for skill in edited_skills.split(",")
                    if skill.strip()
                ]

                duplicate = (
                    edited_name.strip().lower()
                    in [
                        name.lower()
                        for name in employee_names
                        if name != selected_edit_name
                    ]
                )

                if not edited_name.strip():

                    st.error("Employee name cannot be empty.")

                elif not skill_list:

                    st.error("Please enter at least one skill.")

                elif edited_assigned_hours > edited_available_hours:

                    st.error(
                        "Assigned hours cannot exceed available hours."
                    )

                elif duplicate:

                    st.error("Another employee already uses this name.")

                else:

                    try:

                        update_employee_in_database(
                            selected_edit_name,
                            edited_name.strip(),
                            skill_list,
                            int(edited_assigned_hours),
                            int(edited_available_hours)
                        )

                        st.success(
                            f"{edited_name.strip()} updated successfully!"
                        )

                        st.rerun()

                    except sqlite3.Error as error:

                        st.error(f"Database error: {error}")


# ------------------------------------------------------------
# 9C. DELETE EMPLOYEE
# ------------------------------------------------------------

with tab_delete:

    st.subheader("Delete Employee")

    delete_employees = load_employees()

    if delete_employees.empty:

        st.info("No employees available to delete.")

    else:

        selected_delete_name = st.selectbox(
            "Select Employee to Delete",
            delete_employees["Employee"].tolist(),
            key="delete_employee_selection"
        )

        st.warning(
            f"You are about to delete {selected_delete_name}."
        )

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this employee.",
            key="confirm_employee_delete"
        )

        if st.button(
            "Delete Employee",
            type="primary",
            disabled=not confirm_delete
        ):

            try:

                delete_employee_from_database(
                    selected_delete_name
                )

                st.success(
                    f"{selected_delete_name} deleted successfully!"
                )

                st.rerun()

            except sqlite3.Error as error:

                st.error(f"Database error: {error}")


# ============================================================
# 10. PROJECT OVERVIEW
# ============================================================

st.divider()
st.header("Project Overview")

st.dataframe(
    projects,
    width="stretch",
    hide_index=True
)


# ============================================================
# 11. GEMINI CLIENT
# ============================================================

def get_gemini_client():

    if not GEMINI_API_KEY:

        raise ValueError(
            "Gemini API key not found. "
            "Please check your private .env file."
        )

    return genai.Client(
        api_key=GEMINI_API_KEY
    )


# ============================================================
# 12. EMPLOYEE SKILL MATCHING
# ============================================================

def match_employees(request_data, employee_data):

    required_skills = {
        skill.strip().lower()
        for skill in request_data["required_skills"]
    }

    employee_results = []

    required_hours = (
        request_data["estimated_hours"]
        / request_data["employees_required"]
    )

    for _, employee in employee_data.iterrows():

        employee_skills = {
            skill.lower()
            for skill in employee["Skills"]
        }

        matched_skills = required_skills & employee_skills
        missing_skills = required_skills - employee_skills

        match_percentage = (
            len(matched_skills) / len(required_skills) * 100
            if required_skills else 0
        )

        has_capacity = (
            employee["Remaining Hours"] >= required_hours
        )

        is_eligible = (
            not missing_skills and has_capacity
        )

        employee_results.append({

            "Employee": employee["Employee"],

            "Matched Skills": ", ".join(
                sorted(matched_skills)
            ),

            "Missing Skills": ", ".join(
                sorted(missing_skills)
            ),

            "Skill Match (%)": round(
                match_percentage, 1
            ),

            "Remaining Hours": int(
                employee["Remaining Hours"]
            ),

            "Required Hours": round(
                required_hours, 1
            ),

            "Capacity Available": (
                "Yes" if has_capacity else "No"
            ),

            "Eligible": (
                "Yes" if is_eligible else "No"
            )
        })

    results = pd.DataFrame(employee_results)

    if not results.empty:

        results = results.sort_values(
            by=[
                "Eligible",
                "Skill Match (%)",
                "Remaining Hours"
            ],
            ascending=[False, False, False]
        )

    return results


# ============================================================
# 13. GEMINI AI STAFFING ANALYSIS
# ============================================================

def interpret_staffing_request(
    request_data,
    matching_results
):

    client = get_gemini_client()

    prompt = f"""
You are an AI staffing assistant for ResourcePlanner.

Analyze this staffing request and matching data.

REQUEST:
{json.dumps(request_data, ensure_ascii=False)}

EMPLOYEE MATCHING:
{matching_results.to_json(orient="records")}

Return only valid JSON with these fields:

- project
- employees_required
- required_skills
- priority
- estimated_hours
- deadline
- recommended_employees
- staffing_conclusion
- explanation

Each recommended employee must include:

- employee
- matched_skills
- missing_skills
- remaining_hours
- recommendation_reason

Rules:

1. Recommend only employees marked Eligible = Yes.
2. Never invent employee details.
3. Explain if there are not enough eligible employees.
4. Do not claim final allocation feasibility.
5. The optimization solver must validate final allocations.
6. Return valid JSON only.
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    if not response.text:

        raise ValueError("Gemini returned an empty response.")

    result_text = response.text.strip()

    if result_text.startswith("```"):

        result_text = result_text.split("\n", 1)[1]

        result_text = result_text.rsplit("```", 1)[0].strip()

    return json.loads(result_text)


# ============================================================
# 14. STAFFING REQUEST FORM
# ============================================================

st.divider()
st.header("Staffing Request")

with st.form("staffing_request_form"):

    st.subheader("Project Information")

    project_name = st.selectbox(
        "Select Project",
        ["Alpha", "Beta", "Gamma"]
    )

    request = st.text_area(
        "Describe your staffing requirements",
        placeholder=(
            "Example: I need two employees with Python "
            "and SQL skills to support Project Alpha."
        ),
        height=120
    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        priority = st.selectbox(
            "Project Priority",
            ["High", "Medium", "Low"]
        )

        employee_count = st.number_input(
            "Number of Employees Required",
            min_value=1,
            max_value=20,
            value=2
        )

        required_skills = st.text_input(
            "Required Skills",
            placeholder="Python, SQL, Data Analysis"
        )

    with col2:

        estimated_hours = st.number_input(
            "Estimated Working Hours",
            min_value=1,
            max_value=200,
            value=20
        )

        deadline = st.date_input("Project Deadline")
        berlin_today = datetime.now(ZoneInfo("Europe/Berlin")).date()
        st.caption(f"Today's date (Berlin): {berlin_today.strftime('%d %B %Y')}")

    submitted = st.form_submit_button(
        "Submit Staffing Request",
        type="primary",
        use_container_width=True
    )


# ============================================================
def validate_staffing_request(
    project_name, description, employee_count, required_skills,
    deadline_value, database_employee_count
):
    """Validate all staffing fields before any database insert."""
    errors = []
    clean_description = (description or "").strip()

    if not clean_description:
        errors.append("Please describe your staffing requirements.")
    elif len(clean_description) < 10:
        errors.append("Please provide a more detailed description (at least 10 characters).")

    skills = [item.strip() for item in (required_skills or "").split(",") if item.strip()]
    if not skills:
        errors.append("Please enter at least one required skill.")

    berlin_today = datetime.now(ZoneInfo("Europe/Berlin")).date()
    selected_deadline = pd.to_datetime(deadline_value).date()
    if selected_deadline <= berlin_today:
        errors.append(
            f"Invalid deadline: {selected_deadline.strftime('%d %B %Y')} is not in the future. "
            f"Today in Berlin is {berlin_today.strftime('%d %B %Y')}. "
            "Please select a date after today."
        )

    requested_count = int(employee_count)
    if requested_count > int(database_employee_count):
        errors.append(
            f"You requested {requested_count} employees, but only "
            f"{int(database_employee_count)} employee(s) are currently in the database."
        )

    mentioned_projects = []
    for known_project in ("Alpha", "Beta", "Gamma"):
        pattern = rf"\b(?:project\s+)?{re.escape(known_project)}\b"
        if re.search(pattern, clean_description, flags=re.IGNORECASE):
            mentioned_projects.append(known_project)

    if len(mentioned_projects) > 1:
        errors.append(
            "The description mentions more than one project "
            f"({', '.join(mentioned_projects)}). Please describe only the selected project."
        )
    elif mentioned_projects and mentioned_projects[0].casefold() != project_name.casefold():
        errors.append(
            f"You selected Project {project_name}, but the description mentions "
            f"Project {mentioned_projects[0]}. Please make them match."
        )

    unique_skills = []
    seen = set()
    for skill in skills:
        if skill.casefold() not in seen:
            unique_skills.append(skill)
            seen.add(skill.casefold())

    return errors, unique_skills


# 15. SAVE NEW REQUEST
# ============================================================

if submitted:

    current_employee_count = len(load_employees())

    validation_errors, skills_list = validate_staffing_request(
        project_name=project_name,
        description=request,
        employee_count=employee_count,
        required_skills=required_skills,
        deadline_value=deadline,
        database_employee_count=current_employee_count,
    )

    if validation_errors:
        st.error("Staffing request was not submitted. Please correct the following:")
        for error_message in validation_errors:
            st.error(error_message)

    else:
        request_data = {
            "project": project_name,
            "description": request.strip(),
            "priority": priority,
            "employees_required": int(employee_count),
            "required_skills": skills_list,
            "estimated_hours": int(estimated_hours),
            "deadline": str(deadline),
        }

        request_id = uuid.uuid4().hex[:8]

        new_record = {
            "request_id": request_id,
            "submitted_at": datetime.now(
                ZoneInfo("Europe/Berlin")
            ).strftime("%Y-%m-%d %H:%M:%S"),
            "request": request_data,
            "ai_result": None,
            "status": "Pending",
        }

        try:
            save_request_to_database(new_record)
            st.session_state.submitted_request = request_data
            st.session_state.ai_result = None
            st.session_state.current_request_id = request_id
            st.success("Staffing request submitted successfully!")
        except sqlite3.Error as error:
            st.error(f"Database error: {error}")


# 16. REQUEST MATCHING AND AI ANALYSIS
# ============================================================

if st.session_state.submitted_request is not None:

    saved_request = st.session_state.submitted_request

    st.divider()
    st.header("Request Summary")

    st.write("**Project:**", saved_request["project"])
    st.write("**Priority:**", saved_request["priority"])

    st.write(
        "**Employees Required:**",
        saved_request["employees_required"]
    )

    st.write(
        "**Required Skills:**",
        ", ".join(saved_request["required_skills"])
    )

    st.write(
        "**Estimated Hours:**",
        saved_request["estimated_hours"]
    )

    st.write("**Deadline:**", saved_request["deadline"])
    st.write("**Description:**", saved_request["description"])

    st.divider()
    st.header("Employee Skill Matching")

    employees = update_employee_calculations(
        load_employees()
    )

    matching_results = match_employees(
        saved_request,
        employees
    )

    eligible_employees = matching_results[
        matching_results["Eligible"] == "Yes"
    ]

    required_count = saved_request["employees_required"]

    st.metric(
        "Eligible Employees",
        len(eligible_employees)
    )

    st.dataframe(
        matching_results,
        width="stretch",
        hide_index=True
    )

    if len(eligible_employees) >= required_count:

        st.success(
            f"{len(eligible_employees)} employees pass "
            "the preliminary skill and capacity checks."
        )

        st.subheader("Recommended Candidates")

        st.dataframe(
            eligible_employees.head(required_count),
            width="stretch",
            hide_index=True
        )

    else:

        st.warning(
            f"Only {len(eligible_employees)} employees are eligible. "
            f"{required_count} employees are required."
        )

    st.caption(
        "Preliminary individual checks do not guarantee "
        "complete assignment feasibility."
    )

    st.divider()
    st.subheader("Gemini AI Staffing Analysis")

    if st.button(
        "Analyze Request with Gemini AI",
        type="primary"
    ):

        try:

            with st.spinner("Gemini is analyzing your request..."):

                ai_result = interpret_staffing_request(
                    saved_request,
                    matching_results
                )

                with get_connection() as conn:

                    conn.execute(
                        """
                        UPDATE staffing_requests
                        SET ai_result = ?
                        WHERE request_id = ?
                        """,
                        (
                            json.dumps(ai_result),
                            st.session_state.current_request_id
                        )
                    )

                st.session_state.ai_result = ai_result

                st.rerun()

        except Exception as error:

            st.error(f"AI analysis failed: {error}")


    # ========================================================
    # 17. DISPLAY AI RESULTS
    # ========================================================

    if st.session_state.ai_result is not None:

        result = st.session_state.ai_result

        st.success("AI analysis completed successfully!")

        st.subheader("AI Interpretation")

        col1, col2, col3 = st.columns(3)

        col1.metric("Project", result.get("project", "N/A"))

        col2.metric(
            "Employees Required",
            result.get("employees_required", 0)
        )

        col3.metric(
            "Estimated Hours",
            result.get("estimated_hours", 0)
        )

        st.markdown("### AI Employee Recommendations")

        ai_recommendations = result.get(
            "recommended_employees", []
        )

        eligible_names = set(
            eligible_employees["Employee"].tolist()
        )

        valid_recommendations = [
            item
            for item in ai_recommendations
            if item.get("employee") in eligible_names
        ]

        if valid_recommendations:

            for recommendation in valid_recommendations:

                with st.expander(
                    f'👤 {recommendation.get("employee", "Unknown")}'
                ):

                    st.write(
                        "**Matched Skills:**",
                        ", ".join(
                            recommendation.get("matched_skills", [])
                        )
                    )

                    st.write(
                        "**Remaining Hours:**",
                        recommendation.get("remaining_hours", "N/A")
                    )

                    st.write(
                        "**Recommendation Reason:**",
                        recommendation.get(
                            "recommendation_reason",
                            "No reason provided."
                        )
                    )

        else:

            st.warning("No eligible employees were recommended.")

        st.markdown("### Staffing Conclusion")

        st.info(
            result.get(
                "staffing_conclusion",
                "No conclusion available."
            )
        )

        st.markdown("### Gemini AI Explanation")

        st.write(
            result.get(
                "explanation",
                "No explanation available."
            )
        )

        st.warning(
            "Final assignments must be validated by the "
            "optimization solver."
        )

        with st.expander("View Technical AI Response"):

            st.json(result)


# ============================================================
# 18. STAFFING REQUEST HISTORY
# ============================================================

st.divider()
st.header("Staffing Request History")

request_history = load_request_history()

if request_history:

    history_rows = []

    for record in request_history:

        request_data = record["request"]

        history_rows.append({

            "Request ID": record["request_id"],
            "Submitted At": record["submitted_at"],
            "Project": request_data["project"],
            "Priority": request_data["priority"],

            "Employees Required": (
                request_data["employees_required"]
            ),

            "Estimated Hours": (
                request_data["estimated_hours"]
            ),

            "Deadline": request_data["deadline"],

            "AI Analysis": (
                "Completed"
                if record.get("ai_result") is not None
                else "Pending"
            ),

            "Status": record.get("status", "Pending")
        })

    st.dataframe(
        pd.DataFrame(history_rows),
        width="stretch",
        hide_index=True
    )

    # CSV EXPORT

    st.divider()
    st.subheader("Export Staffing Requests")

    export_rows = []

    for record in request_history:

        request_data = record["request"]
        ai_result = record.get("ai_result")

        export_rows.append({

            "Request ID": record["request_id"],
            "Submitted At": record["submitted_at"],
            "Project": request_data["project"],
            "Description": request_data["description"],
            "Priority": request_data["priority"],

            "Employees Required": (
                request_data["employees_required"]
            ),

            "Required Skills": ", ".join(
                request_data["required_skills"]
            ),

            "Estimated Hours": (
                request_data["estimated_hours"]
            ),

            "Deadline": request_data["deadline"],

            "AI Analysis": (
                "Completed"
                if ai_result is not None
                else "Pending"
            ),

            "AI Explanation": (
                ai_result.get("explanation", "")
                if isinstance(ai_result, dict)
                else ""
            ),

            "Status": record.get("status", "Pending")
        })

    export_df = pd.DataFrame(export_rows)

    st.download_button(
        label="📥 Download Staffing Requests (CSV)",
        data=export_df.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name="resourceplanner_staffing_requests.csv",
        mime="text/csv",
        type="primary"
    )

    # REQUEST STATUS

    st.divider()
    st.subheader("Manage Request Status")

    request_options = {
        record["request_id"]: (
            f'{record["request"]["project"]} - '
            f'{record["request_id"]}'
        )
        for record in request_history
    }

    selected_request_id = st.selectbox(
        "Select a staffing request",
        options=list(request_options.keys()),
        format_func=lambda x: request_options[x]
    )

    selected_record = next(
        record
        for record in request_history
        if record["request_id"] == selected_request_id
    )

    status_options = ["Pending", "Approved", "Rejected"]

    current_status = selected_record.get("status", "Pending")

    with st.form(
        key=f"status_form_{selected_request_id}"
    ):

        new_status = st.selectbox(
            "Update Request Status",
            status_options,
            index=status_options.index(current_status),
            key=f"status_select_{selected_request_id}"
        )

        save_status = st.form_submit_button(
            "Save Status",
            type="primary"
        )

        if save_status:

            selected_record["status"] = new_status

            try:

                update_request_in_database(selected_record)

                st.success(
                    f"Request status updated to {new_status}."
                )

                st.rerun()

            except sqlite3.Error as error:

                st.error(f"Database error: {error}")

    st.write(
        "**Current Status:**",
        selected_record["status"]
    )

    # SELECTED REQUEST DETAILS

    st.divider()
    st.subheader("Selected Request Details")

    selected_data = selected_record["request"]

    st.write("**Project:**", selected_data["project"])
    st.write("**Priority:**", selected_data["priority"])

    st.write(
        "**Employees Required:**",
        selected_data["employees_required"]
    )

    st.write(
        "**Required Skills:**",
        ", ".join(selected_data["required_skills"])
    )

    st.write(
        "**Estimated Hours:**",
        selected_data["estimated_hours"]
    )

    st.write("**Deadline:**", selected_data["deadline"])

    st.write("**Description:**", selected_data["description"])

    if selected_record.get("ai_result"):

        st.write("**AI Explanation:**")

        st.write(
            selected_record["ai_result"].get(
                "explanation",
                "No explanation available."
            )
        )

else:

    st.info("No staffing requests have been submitted yet.")


# ============================================================
# 19. FOOTER
# ============================================================

st.divider()

st.caption(
    "ResourcePlanner | AI Project Staffing Optimizer"
)
