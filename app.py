
import streamlit as st
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="ResourcePlanner",
    page_icon="📊",
    layout="wide"
)

# Application title
st.title("📊 ResourcePlanner")
st.subheader("AI Project Staffing Optimizer")

st.write(
    "Manage employees, projects and resource allocation "
    "in one place."
)

# Sample employee data
employees = pd.DataFrame({
    "Employee": ["John", "Sarah", "David", "Emma", "Michael"],
    "Available Hours": [20, 15, 25, 20, 18],
    "Assigned Hours": [12, 10, 15, 12, 8]
})

# Sample project data
projects = pd.DataFrame({
    "Project": ["Alpha", "Beta", "Gamma"],
    "Status": ["In Progress", "In Progress", "Planning"]
})

# Calculate statistics
total_employees = len(employees)
total_projects = len(projects)
assigned_hours = employees["Assigned Hours"].sum()
available_hours = employees["Available Hours"].sum()

# Dashboard statistics
st.divider()
st.header("Dashboard Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Employees", total_employees)
col2.metric("Total Projects", total_projects)
col3.metric("Assigned Hours", assigned_hours)
col4.metric("Available Hours", available_hours)

# Employee workload
st.divider()
st.header("Employee Workload")

employees["Workload (%)"] = (
    employees["Assigned Hours"]
    / employees["Available Hours"] * 100
)

fig = px.bar(
    employees,
    x="Employee",
    y="Workload (%)",
    title="Employee Workload Distribution",
    range_y=[0, 100],
    text_auto=".1f"
)

st.plotly_chart(fig, use_container_width=True)

# Project overview
st.divider()
st.header("Project Overview")

st.dataframe(projects, use_container_width=True)
