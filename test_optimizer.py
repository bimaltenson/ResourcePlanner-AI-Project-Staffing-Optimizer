
"""ResourcePlanner automated evaluation: 30 staffing scenarios + 15 what-if tests.

Run from the project folder:
    .\.venv\Scripts\python.exe test_optimizer.py

This test suite uses synthetic employee data and does not modify resourceplanner.db.
"""

import pandas as pd
from optimizer import optimize_staffing


START = "2027-02-01"
END = "2027-02-10"


def employees_default():
    return pd.DataFrame([
        {"Employee": "Alex", "Skills": ["Python", "SQL"],
         "Assigned Hours": 0, "Available Hours": 20},

        {"Employee": "Noah", "Skills": ["Python", "SQL"],
         "Assigned Hours": 3, "Available Hours": 20},

        {"Employee": "Sophia", "Skills": ["Python", "SQL"],
         "Assigned Hours": 4, "Available Hours": 20},

        {"Employee": "Olivia", "Skills": ["Python", "SQL"],
         "Assigned Hours": 5, "Available Hours": 20},

        {"Employee": "Daniel", "Skills": ["Python", "SQL"],
         "Assigned Hours": 2, "Available Hours": 20},

        {"Employee": "Emma", "Skills": ["Python", "SQL"],
         "Assigned Hours": 1, "Available Hours": 20},

        {"Employee": "James", "Skills": ["Python"],
         "Assigned Hours": 0, "Available Hours": 20},

        {"Employee": "David", "Skills": ["SQL"],
         "Assigned Hours": 0, "Available Hours": 20},
    ])


def request(count=2, hours=20, skills=None, start=START, end=END):
    return {
        "employees_required": count,
        "estimated_hours": hours,
        "required_skills": (
            skills if skills is not None else ["Python", "SQL"]
        ),
        "start_date": start,
        "end_date": end,
    }


def run_staffing_scenarios():
    people = employees_default()
    scenarios = []

    # 1-10: Valid allocations across different team sizes and workloads.
    for count, hours in [
        (1, 5),
        (1, 15),
        (2, 10),
        (2, 20),
        (2, 30),
        (2, 35),
        (3, 20),
        (3, 30),
        (3, 45),
        (4, 40),
    ]:
        scenarios.append((
            f"Valid allocation: {count} employee(s), {hours} hours",
            request(count, hours),
            people,
            None,
            "FEASIBLE"
        ))

    # 11-15: More employees requested than meet the required skill set.
    for count in [7, 8, 9, 10, 12]:
        scenarios.append((
            f"Insufficient qualified team: request {count}",
            request(count, 20),
            people,
            None,
            "INFEASIBLE"
        ))

    # 16-20: Combined remaining capacity is insufficient.
    low_capacity = people.copy()
    low_capacity["Available Hours"] = 4
    low_capacity["Assigned Hours"] = 0

    for hours in [25, 30, 35, 40, 45]:
        scenarios.append((
            f"Insufficient capacity: {hours} hours",
            request(2, hours),
            low_capacity,
            None,
            "INFEASIBLE"
        ))

    # 21-23: Missing required skills / no eligible people.
    for skill in [
        ["Java"],
        ["Python", "Java"],
        ["R", "SQL"]
    ]:
        scenarios.append((
            f"No match for skills: {skill}",
            request(2, 20, skill),
            people,
            None,
            "INFEASIBLE"
        ))

    # 24-26: Invalid request values.
    scenarios.extend([
        (
            "Invalid zero employee count",
            request(0, 20),
            people,
            None,
            "INVALID"
        ),
        (
            "Invalid zero project hours",
            request(2, 0),
            people,
            None,
            "INVALID"
        ),
        (
            "Missing required skills",
            request(2, 20, []),
            people,
            None,
            "INVALID"
        ),
    ])

    # 27: Invalid date range.
    scenarios.append((
        "End date before start date",
        request(
            2,
            20,
            start="2027-02-10",
            end="2027-02-01"
        ),
        people,
        None,
        "INVALID"
    ))

    # 28: Every fully qualified candidate has an overlapping reservation.
    reserved_all = pd.DataFrame([
        {
            "Employee": name,
            "Project": "Existing",
            "Start Date": START,
            "End Date": END,
            "Allocated Hours": 5
        }
        for name in [
            "Alex", "Noah", "Sophia",
            "Olivia", "Daniel", "Emma"
        ]
    ])

    scenarios.append((
        "All qualified employees have date conflicts",
        request(2, 20),
        people,
        reserved_all,
        "INFEASIBLE"
    ))

    # 29: Empty employee database.
    scenarios.append((
        "Empty employee database",
        request(2, 20),
        people.iloc[0:0],
        None,
        "INFEASIBLE"
    ))

    # 30: Reservation outside requested dates must not block employees.
    outside_schedule = pd.DataFrame([
        {
            "Employee": "Alex",
            "Project": "Old Project",
            "Start Date": "2027-03-01",
            "End Date": "2027-03-05",
            "Allocated Hours": 5
        }
    ])

    scenarios.append((
        "Non-overlapping reservation does not block allocation",
        request(2, 20),
        people,
        outside_schedule,
        "FEASIBLE"
    ))

    passed = 0
    failures = []

    for number, (label, req, data, schedule, expected) in enumerate(
        scenarios, 1
    ):
        result = optimize_staffing(req, data, schedule)
        actual = result.get("status")

        if expected == "FEASIBLE":
            ok = actual in ("OPTIMAL", "FEASIBLE")
        else:
            ok = actual == expected

        if expected == "FEASIBLE" and ok:
            ok = (
                len(result.get("assignments", []))
                == req["employees_required"]
                and result.get("total_hours_allocated")
                == req["estimated_hours"]
            )

        if ok:
            passed += 1
            print(
                f"[PASS] Staffing {number:02d}/30 - {label}"
            )
        else:
            failures.append((
                number,
                label,
                expected,
                actual,
                result.get("message")
            ))
            print(
                f"[FAIL] Staffing {number:02d}/30 - {label}: "
                f"expected {expected}, got {actual}"
            )

    return passed, failures


def run_what_if_scenarios():
    people = employees_default()

    cases = [
        # 1-7: One employee or nobody unavailable.
        ([], 10, True),
        (["Alex"], 20, True),
        (["Noah"], 20, True),
        (["Sophia"], 20, True),
        (["Olivia"], 20, True),
        (["Daniel"], 20, True),
        (["Emma"], 20, True),

        # 8-10: Alex and Noah unavailable.
        (["Alex", "Noah"], 20, True),
        (["Alex", "Noah"], 30, True),

        # Corrected: remaining capacity of the best two
        # eligible employees is only 37 hours, not 40.
        (["Alex", "Noah"], 40, False),

        # 11-13: Three or four employees unavailable.
        (["Alex", "Noah", "Sophia"], 20, True),
        (["Alex", "Noah", "Sophia"], 30, True),
        (["Alex", "Noah", "Sophia", "Olivia"], 20, True),

        # 14-15: Not enough eligible employees remain.
        (
            ["Alex", "Noah", "Sophia", "Olivia", "Daniel"],
            20,
            False
        ),
        (
            [
                "Alex", "Noah", "Sophia",
                "Olivia", "Daniel", "Emma"
            ],
            20,
            False
        ),
    ]

    passed = 0
    failures = []

    for number, (unavailable, hours, expected_feasible) in enumerate(
        cases, 1
    ):
        result = optimize_staffing(
            request(2, hours),
            people,
            existing_schedule=None,
            unavailable_employees=unavailable
        )

        actual_feasible = result.get("status") in (
            "OPTIMAL",
            "FEASIBLE"
        )

        ok = actual_feasible == expected_feasible

        if ok and actual_feasible:
            assigned_employees = {
                row["Employee"]
                for row in result["assignments"]
            }

            ok = (
                len(result.get("assignments", [])) == 2
                and result.get("total_hours_allocated") == hours
                and not (set(unavailable) & assigned_employees)
            )

        unavailable_text = (
            ", ".join(unavailable) if unavailable else "None"
        )

        if ok:
            passed += 1
            print(
                f"[PASS] What-if {number:02d}/15 - "
                f"unavailable={unavailable_text}; hours={hours}"
            )
        else:
            failures.append((
                number,
                unavailable,
                hours,
                expected_feasible,
                result
            ))

            print(
                f"[FAIL] What-if {number:02d}/15 - "
                f"unavailable={unavailable}; hours={hours}; "
                f"result={result.get('status')}"
            )

    return passed, failures


if __name__ == "__main__":
    print("=" * 68)
    print("RESOURCEPLANNER - AUTOMATED TEST SUITE")
    print("Synthetic data only; the live SQLite database is not modified.")
    print("=" * 68)

    staffing_passed, staffing_failures = run_staffing_scenarios()

    print()

    whatif_passed, whatif_failures = run_what_if_scenarios()

    total_passed = staffing_passed + whatif_passed
    total_tests = 45

    print("\n" + "=" * 68)
    print(
        f"STAFFING SCENARIOS: {staffing_passed}/30 passed"
    )
    print(
        f"WHAT-IF SCENARIOS:  {whatif_passed}/15 passed"
    )
    print(
        f"TOTAL:              {total_passed}/{total_tests} passed"
    )
    print("=" * 68)

    if staffing_failures or whatif_failures:
        print("\nFAILED TEST DETAILS:")

        for failure in staffing_failures:
            print("Staffing failure:", failure)

        for failure in whatif_failures:
            print("What-if failure:", failure)

        raise SystemExit(1)

    print("All automated scenarios passed.")
