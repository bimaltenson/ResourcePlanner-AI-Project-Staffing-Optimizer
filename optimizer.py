
from ortools.sat.python import cp_model
import pandas as pd


def _dates_overlap(start_a, end_a, start_b, end_b):
    """Check whether two inclusive date ranges overlap."""
    return start_a <= end_b and start_b <= end_a


def optimize_staffing(
    request_data,
    employee_data,
    existing_schedule=None,
    unavailable_employees=None
):
    """Allocate employees using Google OR-Tools CP-SAT."""

    required_count = int(request_data["employees_required"])
    total_hours = int(request_data["estimated_hours"])

    required_skills = {
        str(skill).strip().casefold()
        for skill in request_data["required_skills"]
        if str(skill).strip()
    }

    if employee_data.empty:
        return {
            "status": "INFEASIBLE",
            "assignments": [],
            "message": "No employees are available."
        }

    if required_count <= 0 or total_hours <= 0:
        return {
            "status": "INVALID",
            "assignments": [],
            "message": "Employee count and working hours must be positive."
        }

    if not required_skills:
        return {
            "status": "INVALID",
            "assignments": [],
            "message": "At least one required skill must be specified."
        }

    requested_start = request_data.get("start_date")
    requested_end = request_data.get("end_date")

    if not requested_start or not requested_end:
        return {
            "status": "INVALID",
            "assignments": [],
            "message": "Project start date and end date are required."
        }

    requested_start = pd.to_datetime(requested_start).date()
    requested_end = pd.to_datetime(requested_end).date()

    if requested_end < requested_start:
        return {
            "status": "INVALID",
            "assignments": [],
            "message": "Project end date cannot be before project start date."
        }

    schedule = (
        existing_schedule
        if isinstance(existing_schedule, pd.DataFrame)
        else pd.DataFrame()
    )

    unavailable_names = {
        str(name).strip().casefold()
        for name in (unavailable_employees or [])
    }

    employees = []
    date_conflicts = []
    temporarily_unavailable = []

    for _, employee in employee_data.iterrows():
        name = employee["Employee"]

        if str(name).strip().casefold() in unavailable_names:
            temporarily_unavailable.append(str(name))
            continue

        skills = {
            str(skill).strip().casefold()
            for skill in employee["Skills"]
        }

        assigned = int(employee["Assigned Hours"])
        available = int(employee["Available Hours"])
        remaining = available - assigned

        if not required_skills.issubset(skills) or remaining < 1:
            continue

        overlaps = False

        if not schedule.empty:
            employee_rows = schedule[
                schedule["Employee"].astype(str).str.casefold()
                == str(name).casefold()
            ]

            for _, reservation in employee_rows.iterrows():
                old_start = pd.to_datetime(
                    reservation["Start Date"]
                ).date()

                old_end = pd.to_datetime(
                    reservation["End Date"]
                ).date()

                if _dates_overlap(
                    requested_start,
                    requested_end,
                    old_start,
                    old_end
                ):
                    overlaps = True
                    date_conflicts.append({
                        "Employee": name,
                        "Existing Project": reservation["Project"],
                        "Existing Start": str(old_start),
                        "Existing End": str(old_end)
                    })

        if overlaps:
            continue

        employees.append({
            "name": name,
            "assigned": assigned,
            "available": available,
            "remaining": remaining
        })

    if len(employees) < required_count:
        message = (
            f"Only {len(employees)} employees meet the skill, capacity "
            f"and date-availability conditions. {required_count} are required."
        )

        if date_conflicts:
            message += (
                f" {len(date_conflicts)} overlapping employee reservation(s) "
                "were detected."
            )

        return {
            "status": "INFEASIBLE",
            "assignments": [],
            "message": message,
            "date_conflicts": date_conflicts,
            "temporarily_unavailable": temporarily_unavailable
        }

    if sum(item["remaining"] for item in employees) < total_hours:
        return {
            "status": "INFEASIBLE",
            "assignments": [],
            "message": (
                "Eligible employees do not have enough combined remaining "
                "working hours after excluding date conflicts."
            ),
            "date_conflicts": date_conflicts,
            "temporarily_unavailable": temporarily_unavailable
        }

    model = cp_model.CpModel()
    selected = {}
    allocated_hours = {}

    for i, employee in enumerate(employees):
        selected[i] = model.new_bool_var(f"selected_{i}")

        allocated_hours[i] = model.new_int_var(
            0,
            min(employee["remaining"], total_hours),
            f"hours_{i}"
        )

        model.add(
            allocated_hours[i] <= employee["remaining"] * selected[i]
        )

        model.add(allocated_hours[i] >= selected[i])

    model.add(sum(selected.values()) == required_count)
    model.add(sum(allocated_hours.values()) == total_hours)

    max_workload = model.new_int_var(
        0, 100000, "maximum_workload"
    )

    for i, employee in enumerate(employees):
        assigned_after = employee["assigned"] + allocated_hours[i]

        model.add(
            assigned_after * 1000
            <= max_workload * employee["available"]
            + 100000 * (1 - selected[i])
        )

    model.minimize(max_workload)

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 10
    solver.parameters.num_search_workers = 8

    status = solver.solve(model)

    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return {
            "status": "INFEASIBLE",
            "assignments": [],
            "message": (
                "OR-Tools could not find a feasible employee allocation."
            ),
            "date_conflicts": date_conflicts,
            "temporarily_unavailable": temporarily_unavailable
        }

    assignments = []

    for i, employee in enumerate(employees):
        if solver.value(selected[i]) == 1:
            hours = solver.value(allocated_hours[i])

            final_workload = (
                (employee["assigned"] + hours)
                / employee["available"]
            ) * 100

            assignments.append({
                "Employee": employee["name"],
                "Assigned Hours": employee["assigned"],
                "New Project Hours": hours,
                "Total Assigned Hours": employee["assigned"] + hours,
                "Available Hours": employee["available"],
                "Remaining Hours After Allocation": (
                    employee["remaining"] - hours
                ),
                "Final Workload (%)": round(final_workload, 1)
            })

    assignments.sort(key=lambda item: item["Employee"])

    return {
        "status": (
            "OPTIMAL" if status == cp_model.OPTIMAL else "FEASIBLE"
        ),
        "assignments": assignments,
        "message": (
            "OR-Tools successfully generated an employee allocation."
        ),
        "total_hours_allocated": sum(
            item["New Project Hours"] for item in assignments
        ),
        "maximum_workload_percentage": round(
            max(item["Final Workload (%)"] for item in assignments),
            1
        ),
        "date_conflicts": date_conflicts,
        "temporarily_unavailable": temporarily_unavailable
    }
