
import os
import json
import uuid
from datetime import datetime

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
# 3. EMPLOYEE DATA - 10 EMPLOYEES
# ==================================================

employees = pd.DataFrame({
    "Employee": [
        "John",
        "Sarah",
        "David",
        "Emma",
        "Michael",
        "Olivia",
        "James",
        "Sophia",
        "Daniel",
        "Noah"
    ],

    "Skills": [
        ["Python", "SQL", "Data Analysis"],
        ["Python", "Machine Learning", "Data Analysis"],
        ["SQL", "Database Management"],
        ["Python", "SQL", "Data Analysis", "Excel"],
        ["SQL", "Python", "Data Visualization"],
        ["Python", "SQL", "Machine Learning"],
        ["Python", "Machine Learning", "Data Analysis"],
        ["SQL", "Python", "Machine Learning"],
        ["Python", "SQL", "Data Analysis"],
        ["Python", "SQL", "Machine Learning", "Excel"]
    ],

    "Assigned Hours": [
        15, 12, 10, 8, 12,
        5, 6, 4, 8, 3
    ],

    "Available Hours": [
        20, 20, 18, 20, 20,
        20, 20, 20, 20, 20
    ]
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
# 4. PROJECT DATA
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
# 5. SESSION STATE
# ==================================================

if "submitted_request" not in st.session_state:
    st.session_state.submitted_request = None

if "ai_result" not in st.session_state:
    st.session_state.ai_result = None

if "request_history" not in st.session_state:
    st.session_state.request_history = []

if "current_request_id" not in st.session_state:
    st.session_state.current_request_id = None


# ==================================================
# 6. DASHBOARD OVERVIEW
# ==================================================

st.divider()
st.header("Dashboard Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Employees", len(employees))
col2.metric("Total Projects", len(projects))

col3.metric(
    "Assigned Hours",
    int(employees["Assigned Hours"].sum())
)

col4.metric(
    "Available Hours",
    int(employees["Remaining Hours"].sum())
)


# ==================================================
# 7. EMPLOYEE WORKLOAD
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

st.plotly_chart(fig, width="stretch")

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
# 8. PROJECT OVERVIEW
# ==================================================

st.divider()
st.header("Project Overview")

st.dataframe(
    projects,
    width="stretch",
    hide_index=True
)


# ==================================================
# 9. GEMINI CLIENT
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
# 10. EMPLOYEE SKILL MATCHING
# ==================================================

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

        matched_skills = (
            required_skills & employee_skills
        )

        missing_skills = (
            required_skills - employee_skills
        )

        match_percentage = (
            len(matched_skills) / len(required_skills) * 100
            if required_skills else 0
        )

        has_required_capacity = (
            employee["Remaining Hours"] >= required_hours
        )

        has_all_skills = len(missing_skills) == 0

        is_eligible = (
            has_all_skills and has_required_capacity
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
        ascending=[False, False, False]
    )

    return results


# ==================================================
# 11. GEMINI AI STAFFING ANALYSIS
# ==================================================

def interpret_staffing_request(
    request_data,
    matching_results
):

    client = get_gemini_client()

    employee_data = matching_results.to_dict(
        orient="records"
    )

    prompt = f"""
You are an AI staffing assistant for ResourcePlanner.

Analyze the staffing request and employee matching results.

STAFFING REQUEST:

{json.dumps(request_data, ensure_ascii=False)}

EMPLOYEE MATCHING RESULTS:

{json.dumps(employee_data, ensure_ascii=False)}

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

IMPORTANT RULES:

1. Use only the supplied information.
2. Recommend only employees marked Eligible = Yes.
3. Never invent employee names.
4. Never invent employee skills or availability.
5. Do not change the supplied request values.
6. Explain if there are not enough eligible employees.
7. Do not claim final assignment feasibility.
8. Final allocations must be validated by the optimization solver.
9. Return valid JSON only.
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
            "\n", 1
        )[1]

        result_text = result_text.rsplit(
            "```", 1
        )[0].strip()

    result = json.loads(result_text)

    return result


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

        skills_list = [
            skill.strip()
            for skill in required_skills.split(",")
            if skill.strip()
        ]

        if not skills_list:

            st.warning(
                "Please enter valid required skills."
            )

        else:

            request_data = {

                "project": project_name,

                "description": request.strip(),

                "priority": priority,

                "employees_required": int(
                    employee_count
                ),

                "required_skills": skills_list,

                "estimated_hours": int(
                    estimated_hours
                ),

                "deadline": str(deadline)
            }

            request_id = uuid.uuid4().hex[:8]

            st.session_state.submitted_request = (
                request_data
            )

            st.session_state.ai_result = None

            st.session_state.current_request_id = (
                request_id
            )

            st.session_state.request_history.append({

                "request_id": request_id,

                "submitted_at": datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),

                "request": request_data.copy(),

                "ai_result": None,

                "status": "Pending"
            })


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
    # 15. EMPLOYEE MATCHING RESULTS
    # ==================================================

    st.divider()
    st.header("Employee Skill Matching")

    st.write(
        "The system compares requested skills and "
        "estimated workload against employee records."
    )

    matching_results = match_employees(
        saved_request,
        employees
    )

    eligible_employees = matching_results[
        matching_results["Eligible"] == "Yes"
    ]

    required_employee_count = (
        saved_request["employees_required"]
    )

    st.metric(
        "Eligible Employees",
        len(eligible_employees)
    )

    st.dataframe(
        matching_results,
        width="stretch",
        hide_index=True
    )

    if len(eligible_employees) >= required_employee_count:

        st.success(
            f"{len(eligible_employees)} employees meet "
            "the preliminary skill and capacity checks."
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
        "They do not guarantee that the complete assignment "
        "is feasible across all projects."
    )


    # ==================================================
    # 16. GEMINI AI ANALYSIS
    # ==================================================

    st.divider()
    st.subheader("AI Staffing Request Analysis")

    st.write(
        "Gemini AI analyzes the staffing request and "
        "employee matching results."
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
                    saved_request,
                    matching_results
                )

                st.session_state.ai_result = ai_result

                for record in st.session_state.request_history:

                    if (
                        record["request_id"]
                        == st.session_state.current_request_id
                    ):

                        record["ai_result"] = ai_result
                        break

                st.rerun()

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

        st.markdown("### Staffing Requirements")

        col1, col2 = st.columns(2)

        with col1:

            st.write("**Project Priority**")

            priority_value = result.get(
                "priority", "N/A"
            )

            if priority_value == "High":
                st.error(priority_value)

            elif priority_value == "Medium":
                st.warning(priority_value)

            else:
                st.info(priority_value)

        with col2:

            st.write("**Project Deadline**")
            st.write(result.get("deadline", "N/A"))

        st.write("**Required Skills**")

        skills = result.get("required_skills", [])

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

        # AI EMPLOYEE RECOMMENDATIONS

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

                employee_name = recommendation.get(
                    "employee", "Unknown"
                )

                with st.expander(
                    f"👤 {employee_name}",
                    expanded=True
                ):

                    st.write("**Matched Skills**")

                    st.write(
                        ", ".join(
                            recommendation.get(
                                "matched_skills", []
                            )
                        ) or "None"
                    )

                    st.write("**Missing Skills**")

                    st.write(
                        ", ".join(
                            recommendation.get(
                                "missing_skills", []
                            )
                        ) or "None"
                    )

                    st.write("**Remaining Hours**")

                    st.write(
                        recommendation.get(
                            "remaining_hours", "N/A"
                        )
                    )

                    st.write("**Recommendation Reason**")

                    st.write(
                        recommendation.get(
                            "recommendation_reason",
                            "No reason provided."
                        )
                    )

        else:

            st.warning(
                "No eligible employees were recommended "
                "by the AI analysis."
            )

        st.divider()

        # STAFFING CONCLUSION

        st.markdown("### Staffing Conclusion")

        st.info(
            result.get(
                "staffing_conclusion",
                "No staffing conclusion available."
            )
        )

        st.markdown("### Gemini AI Explanation")

        st.write(
            result.get(
                "explanation",
                "No explanation available."
            )
        )

        st.divider()

        # STAFFING ASSESSMENT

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

        with st.expander("View Technical AI Response"):
            st.json(result)


# ==================================================
# 18. STAFFING REQUEST HISTORY
# ==================================================

st.divider()
st.header("Staffing Request History")

if st.session_state.request_history:

    history_rows = []

    for record in st.session_state.request_history:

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

            "Status": record.get(
                "status", "Pending"
            )
        })

    history_df = pd.DataFrame(history_rows)

    st.dataframe(
        history_df,
        width="stretch",
        hide_index=True
    )

    # ----------------------------------------------
    # CSV EXPORT
    # ----------------------------------------------

    st.divider()
    st.subheader("Export Staffing Requests")

    export_rows = []

    for record in st.session_state.request_history:

        request_data = record["request"]
        ai_result = record.get("ai_result")

        ai_explanation = (
            ai_result.get("explanation", "")
            if isinstance(ai_result, dict)
            else ""
        )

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

            "AI Explanation": ai_explanation,

            "Status": record.get("status", "Pending")
        })

    export_df = pd.DataFrame(export_rows)

    csv_data = export_df.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="📥 Download Staffing Requests (CSV)",
        data=csv_data,
        file_name="resourceplanner_staffing_requests.csv",
        mime="text/csv",
        type="primary"
    )

    # ----------------------------------------------
    # SELECT HISTORICAL REQUEST
    # ----------------------------------------------

    st.divider()
    st.subheader("Manage Request Status")

    request_options = {
        record["request_id"]: (
            f'{record["request"]["project"]} - '
            f'{record["request_id"]}'
        )
        for record in st.session_state.request_history
    }

    selected_request_id = st.selectbox(
        "Select a staffing request",
        options=list(request_options.keys()),
        format_func=lambda x: request_options[x]
    )

    selected_record = next(
        record
        for record in st.session_state.request_history
        if record["request_id"] == selected_request_id
    )

    # ----------------------------------------------
    # UPDATE STATUS
    # ----------------------------------------------

    status_options = [
        "Pending",
        "Approved",
        "Rejected"
    ]

    current_status = selected_record.get(
        "status", "Pending"
    )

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

            st.success(
                f"Request status updated to {new_status}."
            )

            st.rerun()

    st.write("**Current Status**")
    st.write(selected_record.get("status", "Pending"))

    # ----------------------------------------------
    # REQUEST DETAILS
    # ----------------------------------------------

    st.divider()
    st.subheader("Selected Request Details")

    saved_request = selected_record["request"]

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

    st.write(
        "**Deadline:**",
        saved_request["deadline"]
    )

    st.write(
        "**Description:**",
        saved_request["description"]
    )

    if selected_record.get("ai_result"):

        st.write("**AI Explanation:**")

        st.write(
            selected_record["ai_result"].get(
                "explanation",
                "No explanation available."
            )
        )

else:

    st.info(
        "No staffing requests have been submitted yet."
    )


# ==================================================
# 19. FOOTER
# ==================================================

st.divider()

st.caption(
    "ResourcePlanner | AI Project Staffing Optimizer"
)
