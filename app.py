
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
# 2. INITIAL EMPLOYEE DATA
# ==================================================

def create_initial_employees():

    data = {
        "Employee": [
            "John", "Sarah", "David", "Emma", "Michael",
            "Olivia", "James", "Sophia", "Daniel", "Noah"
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
            15, 12, 10, 8, 12, 5, 6, 4, 8, 3
        ],

        "Available Hours": [
            20, 20, 18, 20, 20, 20, 20, 20, 20, 20
        ]
    }

    return pd.DataFrame(data)


def update_employee_calculations(data):

    data = data.copy()

    data["Remaining Hours"] = (
        data["Available Hours"] - data["Assigned Hours"]
    )

    data["Workload (%)"] = (
        data["Assigned Hours"]
        / data["Available Hours"]
        * 100
    )

    return data


# ==================================================
# 3. SESSION STATE
# ==================================================

if "employees" not in st.session_state:
    st.session_state.employees = create_initial_employees()

if "submitted_request" not in st.session_state:
    st.session_state.submitted_request = None

if "ai_result" not in st.session_state:
    st.session_state.ai_result = None

if "request_history" not in st.session_state:
    st.session_state.request_history = []

if "current_request_id" not in st.session_state:
    st.session_state.current_request_id = None

employees = update_employee_calculations(
    st.session_state.employees
)

st.session_state.employees = employees


# ==================================================
# 4. PROJECT DATA
# ==================================================

projects = pd.DataFrame({
    "Project": ["Alpha", "Beta", "Gamma"],
    "Status": ["In Progress", "In Progress", "Planning"]
})


# ==================================================
# 5. PAGE HEADER
# ==================================================

st.title("📊 ResourcePlanner")
st.subheader("AI Project Staffing Optimizer")

st.write(
    "Manage employees, projects and resource allocation "
    "in one place."
)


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

if not employees.empty:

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

else:
    st.info("No employees available.")


# ==================================================
# 8. EMPLOYEE MANAGEMENT
# ==================================================

st.divider()
st.header("Employee Management")

st.write(
    "Add new employees, edit employee information "
    "or remove employees from the system."
)

tab_add, tab_edit, tab_delete = st.tabs([
    "➕ Add Employee",
    "✏️ Edit Employee",
    "🗑️ Delete Employee"
])


# --------------------------------------------------
# 8A. ADD EMPLOYEE
# --------------------------------------------------

with tab_add:

    st.subheader("Add New Employee")

    with st.form("add_employee_form"):

        new_name = st.text_input(
            "Employee Name",
            placeholder="Enter employee name"
        )

        new_skills = st.text_input(
            "Employee Skills",
            placeholder="Python, SQL, Data Analysis"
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

        add_employee_button = st.form_submit_button(
            "Add Employee",
            type="primary"
        )

        if add_employee_button:

            if not new_name.strip():

                st.error("Please enter an employee name.")

            elif not new_skills.strip():

                st.error("Please enter at least one skill.")

            elif new_assigned_hours > new_available_hours:

                st.error(
                    "Assigned hours cannot exceed available hours."
                )

            elif (
                employees["Employee"].str.lower()
                == new_name.strip().lower()
            ).any():

                st.error("An employee with this name already exists.")

            else:

                skill_list = [
                    skill.strip()
                    for skill in new_skills.split(",")
                    if skill.strip()
                ]

                new_employee = pd.DataFrame([{
                    "Employee": new_name.strip(),
                    "Skills": skill_list,
                    "Assigned Hours": int(new_assigned_hours),
                    "Available Hours": int(new_available_hours)
                }])

                st.session_state.employees = pd.concat(
                    [
                        st.session_state.employees,
                        new_employee
                    ],
                    ignore_index=True
                )

                st.success(
                    f"{new_name.strip()} added successfully!"
                )

                st.rerun()


# --------------------------------------------------
# 8B. EDIT EMPLOYEE
# --------------------------------------------------

with tab_edit:

    st.subheader("Edit Employee Information")

    if employees.empty:

        st.info("There are no employees to edit.")

    else:

        employee_names = employees["Employee"].tolist()

        selected_edit_name = st.selectbox(
            "Select Employee",
            employee_names,
            key="edit_employee_selection"
        )

        selected_employee = employees[
            employees["Employee"] == selected_edit_name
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

            update_employee_button = st.form_submit_button(
                "Save Employee Changes",
                type="primary"
            )

            if update_employee_button:

                duplicate_name = (
                    employees["Employee"].str.lower()
                    == edited_name.strip().lower()
                )

                duplicate_name &= (
                    employees["Employee"] != selected_edit_name
                )

                if not edited_name.strip():

                    st.error("Employee name cannot be empty.")

                elif not edited_skills.strip():

                    st.error("Please enter at least one skill.")

                elif edited_assigned_hours > edited_available_hours:

                    st.error(
                        "Assigned hours cannot exceed available hours."
                    )

                elif duplicate_name.any():

                    st.error(
                        "Another employee already uses this name."
                    )

                else:

                    edited_skill_list = [
                        skill.strip()
                        for skill in edited_skills.split(",")
                        if skill.strip()
                    ]

                    employee_index = (
                        st.session_state.employees[
                            "Employee"
                        ] == selected_edit_name
                    )

                    st.session_state.employees.loc[
                        employee_index, "Employee"
                    ] = edited_name.strip()

                    st.session_state.employees.loc[
                        employee_index, "Skills"
                    ] = pd.Series(
                        [edited_skill_list],
                        index=st.session_state.employees.index[
                            employee_index
                        ]
                    )

                    st.session_state.employees.loc[
                        employee_index, "Assigned Hours"
                    ] = int(edited_assigned_hours)

                    st.session_state.employees.loc[
                        employee_index, "Available Hours"
                    ] = int(edited_available_hours)

                    st.success(
                        f"{edited_name.strip()} updated successfully!"
                    )

                    st.rerun()


# --------------------------------------------------
# 8C. DELETE EMPLOYEE
# --------------------------------------------------

with tab_delete:

    st.subheader("Delete Employee")

    if employees.empty:

        st.info("There are no employees to delete.")

    else:

        selected_delete_name = st.selectbox(
            "Select Employee to Delete",
            employees["Employee"].tolist(),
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

            st.session_state.employees = (
                st.session_state.employees[
                    st.session_state.employees["Employee"]
                    != selected_delete_name
                ].reset_index(drop=True)
            )

            st.success(
                f"{selected_delete_name} deleted successfully!"
            )

            st.rerun()


# ==================================================
# 9. PROJECT OVERVIEW
# ==================================================

st.divider()
st.header("Project Overview")

st.dataframe(
    projects,
    width="stretch",
    hide_index=True
)


# ==================================================
# 10. GEMINI CLIENT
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
# 11. EMPLOYEE SKILL MATCHING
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

        matched_skills = required_skills & employee_skills
        missing_skills = required_skills - employee_skills

        match_percentage = (
            len(matched_skills) / len(required_skills) * 100
            if required_skills else 0
        )

        has_required_capacity = (
            employee["Remaining Hours"] >= required_hours
        )

        is_eligible = (
            len(missing_skills) == 0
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


# ==================================================
# 12. GEMINI AI STAFFING ANALYSIS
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

Rules:

1. Use only supplied information.
2. Recommend only employees marked Eligible = Yes.
3. Do not invent employee names, skills or availability.
4. Do not change request values.
5. Explain if there are not enough eligible employees.
6. Do not claim final assignment feasibility.
7. The optimization solver must validate final allocations.
8. Return valid JSON only.
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    result_text = response.text.strip()

    if result_text.startswith("```"):

        result_text = result_text.split(
            "\n", 1
        )[1]

        result_text = result_text.rsplit(
            "```", 1
        )[0].strip()

    return json.loads(result_text)


# ==================================================
# 13. STAFFING REQUEST FORM
# ==================================================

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

    submitted = st.form_submit_button(
        "Submit Staffing Request",
        type="primary",
        use_container_width=True
    )


# ==================================================
# 14. VALIDATE AND SAVE REQUEST
# ==================================================

if submitted:

    if not request.strip():

        st.warning("Please describe your staffing requirements.")

    elif not required_skills.strip():

        st.warning("Please enter at least one required skill.")

    else:

        skills_list = [
            skill.strip()
            for skill in required_skills.split(",")
            if skill.strip()
        ]

        request_data = {

            "project": project_name,
            "description": request.strip(),
            "priority": priority,
            "employees_required": int(employee_count),
            "required_skills": skills_list,
            "estimated_hours": int(estimated_hours),
            "deadline": str(deadline)
        }

        request_id = uuid.uuid4().hex[:8]

        st.session_state.submitted_request = request_data
        st.session_state.ai_result = None
        st.session_state.current_request_id = request_id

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
# 15. DISPLAY REQUEST AND MATCHING RESULTS
# ==================================================

if st.session_state.submitted_request is not None:

    saved_request = st.session_state.submitted_request

    st.divider()
    st.success("Your staffing request has been submitted successfully!")

    st.subheader("Request Summary")

    col1, col2 = st.columns(2)

    with col1:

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

    with col2:

        st.write(
            "**Estimated Working Hours:**",
            saved_request["estimated_hours"]
        )

        st.write("**Project Deadline:**", saved_request["deadline"])

    st.write("**Staffing Description:**", saved_request["description"])

    # ----------------------------------------------
    # MATCHING
    # ----------------------------------------------

    st.divider()
    st.header("Employee Skill Matching")

    # Always use the current employee records.
    employees = update_employee_calculations(
        st.session_state.employees
    )

    matching_results = match_employees(
        saved_request,
        employees
    )

    eligible_employees = matching_results[
        matching_results["Eligible"] == "Yes"
    ]

    required_employee_count = saved_request["employees_required"]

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
            eligible_employees.head(required_employee_count),
            width="stretch",
            hide_index=True
        )

    else:

        st.warning(
            f"Only {len(eligible_employees)} employees meet "
            f"all individual skill and capacity checks. "
            f"{required_employee_count} employees are required."
        )

    st.caption(
        "These are preliminary individual checks. "
        "They do not guarantee complete assignment feasibility."
    )


    # ==================================================
    # 16. GEMINI AI ANALYSIS
    # ==================================================

    st.divider()
    st.subheader("AI Staffing Request Analysis")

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

            st.error(f"AI analysis failed: {error}")


    # ==================================================
    # 17. DISPLAY AI RESULTS
    # ==================================================

    if st.session_state.ai_result is not None:

        result = st.session_state.ai_result

        st.success("AI analysis completed successfully!")

        st.subheader("AI Interpretation")

        st.markdown("### Project Overview")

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
                    f'👤 {recommendation.get("employee", "Unknown")}',
                    expanded=True
                ):

                    st.write(
                        "**Matched Skills:**",
                        ", ".join(
                            recommendation.get("matched_skills", [])
                        ) or "None"
                    )

                    st.write(
                        "**Missing Skills:**",
                        ", ".join(
                            recommendation.get("missing_skills", [])
                        ) or "None"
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

            st.warning(
                "No eligible employees were recommended by Gemini."
            )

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

        if len(eligible_employees) >= required_employee_count:

            st.success(
                "Enough employees pass the preliminary checks."
            )

        else:

            st.warning(
                "There are not enough individually eligible employees."
            )

        st.warning(
            "Final assignment feasibility must be validated "
            "by the optimization solver."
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

            "Status": record.get("status", "Pending")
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
    # MANAGE REQUEST STATUS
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

            st.success(
                f"Request status updated to {new_status}."
            )

            st.rerun()

    st.write("**Current Status:**", selected_record["status"])

    # ----------------------------------------------
    # SELECTED REQUEST DETAILS
    # ----------------------------------------------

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


# ==================================================
# 19. FOOTER
# ==================================================

st.divider()

st.caption(
    "ResourcePlanner | AI Project Staffing Optimizer"
)
