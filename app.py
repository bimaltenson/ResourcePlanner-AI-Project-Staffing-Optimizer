
import os
import json
import streamlit as st
import pandas as pd
import plotly.express as px

from dotenv import load_dotenv
from google import genai


# ==================================================
# 1. CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="ResourcePlanner",
    page_icon="📊",
    layout="wide"
)

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


# ==================================================
# 2. PAGE HEADER
# ==================================================

st.title("📊 ResourcePlanner")
st.subheader("AI Project Staffing Optimizer")

st.write(
    "Manage employees, projects and resource allocation "
    "in one place."
)


# ==================================================
# 3. SAMPLE EMPLOYEE DATA
# ==================================================

employees = pd.DataFrame({
    "Employee": [
        "John",
        "Sarah",
        "David",
        "Emma",
        "Michael"
    ],

    "Skills": [
        ["Python", "SQL", "Data Analysis"],
        ["Python", "Machine Learning", "Data Analysis"],
        ["SQL", "Database Management"],
        ["Python", "SQL", "Data Analysis", "Excel"],
        ["SQL", "Python", "Data Visualization"]
    ],

    "Assigned Hours": [15, 12, 10, 8, 12],

    "Available Hours": [20, 20, 18, 20, 20]
})

employees["Remaining Hours"] = (
    employees["Available Hours"]
    - employees["Assigned Hours"]
)

employees["Workload (%)"] = (
    employees["Assigned Hours"]
    / employees["Available Hours"]
    * 100
)


# ==================================================
# 4. SAMPLE PROJECT DATA
# ==================================================

projects = pd.DataFrame({
    "Project": ["Alpha", "Beta", "Gamma"],

    "Status": [
        "In Progress",
        "In Progress",
        "Planning"
    ]
})


# ==================================================
# 5. DASHBOARD OVERVIEW
# ==================================================

st.divider()

st.header("Dashboard Overview")

total_employees = len(employees)

total_projects = len(projects)

assigned_hours = int(
    employees["Assigned Hours"].sum()
)

remaining_hours = int(
    employees["Remaining Hours"].sum()
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Employees",
    total_employees
)

col2.metric(
    "Total Projects",
    total_projects
)

col3.metric(
    "Assigned Hours",
    assigned_hours
)

col4.metric(
    "Available Hours",
    remaining_hours
)


# ==================================================
# 6. EMPLOYEE WORKLOAD
# ==================================================

st.divider()

st.header("Employee Workload")

fig = px.bar(
    employees,
    x="Employee",
    y="Workload (%)",
    title="Employee Workload Distribution",
    range_y=[0, 100],
    text_auto=".1f"
)

st.plotly_chart(
    fig,
    width="stretch"
)

st.subheader("Employee Details")

employee_display = employees.copy()

employee_display["Skills"] = (
    employee_display["Skills"].apply(
        lambda skills: ", ".join(skills)
    )
)

st.dataframe(
    employee_display,
    width="stretch",
    hide_index=True
)


# ==================================================
# 7. PROJECT OVERVIEW
# ==================================================

st.divider()

st.header("Project Overview")

st.dataframe(
    projects,
    width="stretch",
    hide_index=True
)


# ==================================================
# 8. GEMINI CLIENT
# ==================================================

def get_gemini_client():

    if not GEMINI_API_KEY:

        raise ValueError(
            "Gemini API key not found. "
            "Please check your private .env file."
        )

    return genai.Client(
        api_key=GEMINI_API_KEY
    )


# ==================================================
# 9. GEMINI AI STAFFING ANALYSIS
# ==================================================

def interpret_staffing_request(request_data):

    client = get_gemini_client()

    prompt = f"""
You are an AI staffing assistant for ResourcePlanner.

Analyze the following staffing request.

Return only valid JSON with these fields:

- project
- employees_required
- required_skills
- priority
- estimated_hours
- deadline
- explanation

Instructions:

1. Use only the supplied information.
2. Do not invent employee names.
3. Do not invent employee availability.
4. Do not claim that an assignment is feasible.
5. Do not change the supplied numbers or deadline.
6. Identify missing information clearly.
7. Provide a clear and useful explanation.

Staffing request:

{json.dumps(request_data, ensure_ascii=False)}
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    if not response.text:

        raise ValueError(
            "Gemini returned an empty response."
        )

    result_text = response.text.strip()

    if result_text.startswith("```"):

        result_text = result_text.split(
            "\n",
            1
        )[1]

        result_text = result_text.rsplit(
            "```",
            1
        )[0].strip()

    return json.loads(result_text)


# ==================================================
# 10. EMPLOYEE SKILL MATCHING
# ==================================================

def match_employees(request_data, employee_data):

    required_skills = {
        skill.lower()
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

        matched_skills = (
            required_skills & employee_skills
        )

        missing_skills = (
            required_skills - employee_skills
        )

        if required_skills:

            match_percentage = (
                len(matched_skills)
                / len(required_skills)
            ) * 100

        else:

            match_percentage = 0

        has_required_capacity = (
            employee["Remaining Hours"] >= required_hours
        )

        has_all_skills = (
            len(missing_skills) == 0
        )

        is_eligible = (
            has_all_skills
            and has_required_capacity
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
                match_percentage,
                1
            ),

            "Remaining Hours": int(
                employee["Remaining Hours"]
            ),

            "Required Hours": round(
                required_hours,
                1
            ),

            "Capacity Available": (
                "Yes" if has_required_capacity else "No"
            ),

            "Eligible": (
                "Yes" if is_eligible else "No"
            )
        })

    results = pd.DataFrame(employee_results)

    results = results.sort_values(
        by=[
            "Eligible",
            "Skill Match (%)",
            "Remaining Hours"
        ],
        ascending=[
            False,
            False,
            False
        ]
    )

    return results


# ==================================================
# 11. SESSION STATE
# ==================================================

if "submitted_request" not in st.session_state:

    st.session_state.submitted_request = None


if "ai_result" not in st.session_state:

    st.session_state.ai_result = None


# ==================================================
# 12. STAFFING REQUEST FORM
# ==================================================

st.divider()

st.header("Staffing Request")

st.write(
    "Describe your project requirements and specify "
    "the employees, skills, working hours and deadline."
)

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

    st.subheader("Staffing Requirements")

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
            value=2,
            step=1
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
            value=20,
            step=1
        )

        deadline = st.date_input(
            "Project Deadline"
        )

    st.caption(
        "Enter multiple skills separated by commas."
    )

    submitted = st.form_submit_button(
        "Submit Staffing Request",
        type="primary",
        use_container_width=True
    )


# ==================================================
# 13. VALIDATE AND SAVE REQUEST
# ==================================================

if submitted:

    if not request.strip():

        st.warning(
            "Please describe your staffing requirements."
        )

    elif not required_skills.strip():

        st.warning(
            "Please enter at least one required skill."
        )

    else:

        request_data = {

            "project": project_name,

            "description": request.strip(),

            "priority": priority,

            "employees_required": int(
                employee_count
            ),

            "required_skills": [
                skill.strip()
                for skill in required_skills.split(",")
                if skill.strip()
            ],

            "estimated_hours": int(
                estimated_hours
            ),

            "deadline": str(deadline)
        }

        st.session_state.submitted_request = (
            request_data
        )

        st.session_state.ai_result = None


# ==================================================
# 14. DISPLAY REQUEST SUMMARY
# ==================================================

if st.session_state.submitted_request is not None:

    saved_request = (
        st.session_state.submitted_request
    )

    st.divider()

    st.success(
        "Your staffing request has been submitted successfully!"
    )

    st.subheader("Request Summary")

    col1, col2 = st.columns(2)

    with col1:

        st.write("**Project**")
        st.write(saved_request["project"])

        st.write("**Priority**")
        st.write(saved_request["priority"])

        st.write("**Employees Required**")
        st.write(saved_request["employees_required"])

        st.write("**Required Skills**")

        st.write(
            ", ".join(saved_request["required_skills"])
        )

    with col2:

        st.write("**Estimated Working Hours**")
        st.write(saved_request["estimated_hours"])

        st.write("**Project Deadline**")
        st.write(saved_request["deadline"])

    st.write("**Staffing Description**")

    st.write(saved_request["description"])


    # ==================================================
    # 15. EMPLOYEE SKILL MATCHING RESULTS
    # ==================================================

    st.divider()

    st.header("Employee Skill Matching")

    st.write(
        "The system compares the requested skills "
        "and estimated workload against the sample "
        "employee records."
    )

    matching_results = match_employees(
        saved_request,
        employees
    )

    eligible_employees = matching_results[
        matching_results["Eligible"] == "Yes"
    ]

    st.metric(
        "Eligible Employees",
        len(eligible_employees)
    )

    st.dataframe(
        matching_results,
        width="stretch",
        hide_index=True
    )

    required_employee_count = (
        saved_request["employees_required"]
    )

    if len(eligible_employees) >= required_employee_count:

        st.success(
            f"{len(eligible_employees)} employees meet "
            "the current skill and individual capacity checks."
        )

        st.subheader("Recommended Candidates")

        st.dataframe(
            eligible_employees.head(
                required_employee_count
            ),
            width="stretch",
            hide_index=True
        )

    else:

        st.warning(
            f"Only {len(eligible_employees)} employees "
            f"meet all individual skill and capacity checks. "
            f"{required_employee_count} employees are required."
        )

        st.write(
            "Consider adjusting the staffing request "
            "or reviewing the employee skill records."
        )

    st.caption(
        "These are preliminary individual checks. "
        "They do not yet guarantee that the complete "
        "assignment is feasible across all projects."
    )


    # ==================================================
    # 16. GEMINI AI ANALYSIS
    # ==================================================

    st.divider()

    st.subheader("AI Staffing Request Analysis")

    st.write(
        "Gemini AI interprets the manager's request "
        "and provides a structured explanation."
    )

    if st.button(
        "Analyze Request with Gemini AI",
        type="primary"
    ):

        try:

            with st.spinner(
                "Gemini is analyzing your staffing request..."
            ):

                ai_result = interpret_staffing_request(
                    saved_request
                )

                st.session_state.ai_result = ai_result

        except Exception as error:

            st.error(
                f"AI analysis failed: {error}"
            )


    # ==================================================
    # 17. DISPLAY AI RESULTS
    # ==================================================

    if st.session_state.ai_result is not None:

        result = st.session_state.ai_result

        st.success(
            "AI analysis completed successfully!"
        )

        st.subheader("AI Interpretation")

        # ----------------------------------------------
        # PROJECT OVERVIEW
        # ----------------------------------------------

        st.markdown("### Project Overview")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Project",
            result.get("project", "N/A")
        )

        col2.metric(
            "Employees Required",
            result.get("employees_required", 0)
        )

        col3.metric(
            "Estimated Hours",
            result.get("estimated_hours", 0)
        )

        st.divider()

        # ----------------------------------------------
        # STAFFING REQUIREMENTS
        # ----------------------------------------------

        st.markdown("### Staffing Requirements")

        col1, col2 = st.columns(2)

        with col1:

            st.write("**Project Priority**")

            priority_value = result.get(
                "priority",
                "N/A"
            )

            if priority_value == "High":

                st.error(priority_value)

            elif priority_value == "Medium":

                st.warning(priority_value)

            else:

                st.info(priority_value)

        with col2:

            st.write("**Project Deadline**")

            st.write(
                result.get("deadline", "N/A")
            )

        st.write("**Required Skills**")

        skills = result.get(
            "required_skills",
            []
        )

        if isinstance(skills, list) and skills:

            skill_columns = st.columns(
                min(len(skills), 3)
            )

            for index, skill in enumerate(skills):

                with skill_columns[
                    index % len(skill_columns)
                ]:

                    st.info(f"✓ {skill}")

        else:

            st.write("No skills specified.")

        st.divider()

        # ----------------------------------------------
        # GEMINI EXPLANATION
        # ----------------------------------------------

        st.markdown("### Gemini AI Explanation")

        explanation = result.get(
            "explanation",
            "No explanation available."
        )

        st.info(explanation)

        st.divider()

        # ----------------------------------------------
        # STAFFING ASSESSMENT
        # ----------------------------------------------

        st.markdown("### Staffing Assessment")

        if len(eligible_employees) >= required_employee_count:

            st.success(
                "The required number of employees pass "
                "the preliminary individual skill and "
                "capacity checks."
            )

        else:

            st.warning(
                "The current employee records do not "
                "contain enough individually eligible "
                "employees for this request."
            )

        st.warning(
            "Final assignment feasibility must be "
            "verified by the optimization solver using "
            "all employee commitments, project deadlines "
            "and workload constraints."
        )

        # ----------------------------------------------
        # TECHNICAL RESPONSE
        # ----------------------------------------------

        with st.expander("View Technical AI Response"):

            st.json(result)


# ==================================================
# 18. FOOTER
# ==================================================

st.divider()

st.caption(
    "ResourcePlanner | AI Project Staffing Optimizer"
)
