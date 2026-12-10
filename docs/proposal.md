# ResourcePlanner – AI Project Staffing Optimizer

## 1. Project Overview

Managing employees across several projects can be challenging, especially when each project has different requirements, deadlines and priorities. Managers need to consider employees' skills, availability and existing workload before assigning them to new tasks.

ResourcePlanner is an AI-powered project staffing and resource allocation system designed to make this process easier. It will help managers distribute tasks among employees, monitor workloads and identify possible scheduling problems before they affect project deadlines.

The system will combine AI assistance with an optimization solver. Managers will be able to describe their staffing requirements in everyday language. The AI component will help convert these requests into structured requirements, while the optimization solver will check whether the proposed assignments are realistic and satisfy the defined constraints.

The main goal is to create a practical application that helps managers make better staffing decisions while keeping workloads balanced and project schedules achievable.

## 2. Problem Statement

When several projects are running at the same time, managers often find it difficult to decide which employees should work on each task. Employees may have different skills, working hours and existing responsibilities. Some may already have too much work, while others may have the required skills but are not assigned to suitable tasks.

Managing these decisions manually can result in workload imbalances, skill mismatches, scheduling conflicts and missed deadlines. The situation becomes even more complicated when an employee becomes unavailable, a deadline changes or an urgent task is added.

ResourcePlanner aims to address these problems by providing a structured way to plan and manage employee assignments. It will analyse project requirements, employee skills and available working hours to generate suitable staffing plans. It will also highlight situations where the available resources are not sufficient and help managers explore alternative solutions.

## 3. Intended Users

The main intended users of ResourcePlanner are:

- **Project Managers:** They can create projects, define tasks, set priorities and assign employees.
- **Resource Managers:** They can monitor employee availability, skills and workloads across multiple projects.
- **Team Managers:** They can review assignments and understand how work is distributed among team members.
- **Employees:** They can view their assigned tasks and workload, according to their access permissions.

The application will mainly focus on helping managers make staffing decisions across several projects within one fictional organization.

## 4. Project Objectives

The project aims to achieve the following objectives:

1. Build a central workspace for managing employees, projects, tasks and skills.
2. Consider employee availability and existing commitments when assigning work.
3. Use AI to interpret staffing requests written in natural language.
4. Use an optimization solver to generate assignments that satisfy the required constraints.
5. Identify employee overload, missing skills and potential deadline conflicts.
6. Display project schedules and employee workloads through clear visualizations.
7. Allow managers to test changes, such as employee absences or urgent tasks, before approving a revised plan.
8. Explain why an assignment is selected or why a requested allocation is not possible.

## 5. Functional Requirements

The application will include the following main features.

### 5.1 Employee and Project Management

- Add, edit and manage employee information.
- Record employee skills and skill levels.
- Store employee working hours and availability.
- Create projects with priorities and deadlines.
- Add tasks with estimated effort, required skills and dependencies.
- Import employee and project information from CSV files.
- Validate imported information and report missing or incorrect values.

### 5.2 Natural Language Requirement Entry

Managers will be able to describe their staffing preferences using everyday language.

For example:

"Give Project Alpha priority this week and avoid assigning more than 30 hours to any employee."

The AI component will interpret the request and convert it into structured requirements. Managers will be able to review and confirm these requirements before they are passed to the optimization component.

### 5.3 Employee Skill and Capacity Matching

The system will compare the skills required for each task with the skills recorded for employees.

It will also calculate the available working hours of each employee by considering their existing commitments and assigned tasks.

Employees should only receive assignments that satisfy the defined skill and availability requirements.

### 5.4 Task Allocation and Optimization

The application will use an optimization solver to generate suitable employee assignments.

The solver will consider:

- Employee skills and required task skills.
- Available working hours.
- Existing employee commitments.
- Task effort estimates.
- Project deadlines and priorities.
- Dependencies between tasks.
- Workload distribution across employees.

The system will aim to allocate work efficiently while respecting the defined hard constraints and considering the manager's preferences.

### 5.5 Workload and Schedule Visualization

The application will provide visual information to help managers understand the generated plan.

Planned visualizations include:

- Employee workload charts.
- Individual workload heatmaps.
- Project timelines.
- Task assignment tables.
- Employee availability summaries.
- Explanations of selected and rejected assignments.

### 5.6 What-If Planning

Managers will be able to test changes without immediately replacing the approved plan.

Examples include:

- Removing an employee from the available workforce.
- Adding an urgent task.
- Changing a project deadline.
- Increasing or decreasing estimated task effort.
- Changing project priorities.

The application will generate a revised plan and show how it differs from the previous version.

### 5.7 Conflict Detection and Explanation

The system will identify situations where a requested allocation cannot be completed.

Examples include insufficient employee capacity, missing required skills and unrealistic deadlines.

Instead of generating an invalid schedule, the application will explain the problem and suggest alternatives that respect the defined constraints.

### 5.8 Plan Approval and Export

Managers will be able to review and approve staffing plans.

The application will support saving draft and approved plan versions. It will also provide suitable access permissions for managers and employees.

Approved schedules and work allocation tables will be available for export.

## 6. Non-Functional Requirements

The application must meet the following quality and reliability requirements:

- **Accuracy:** Capacity calculations and constraint checks must produce consistent results.
- **Reliability:** The application should handle invalid inputs and recover from common errors without losing important information.
- **Transparency:** Managers should be able to understand the reasons behind staffing recommendations.
- **Fairness:** Workload distribution should be evaluated using clear and documented criteria.
- **Reproducibility:** The same input data and optimization settings should produce reproducible results.
- **Performance:** The optimization process should have a defined time limit and report partial results honestly when a complete solution cannot be found.
- **Data protection:** The project will use fictional employee and project information rather than real personal data.
- **Access control:** Users should only be able to access or modify information permitted by their assigned roles.
- **Auditability:** Approved plans and their approval history should be preserved.
- **Maintainability:** The application should have a clear project structure, documented setup instructions and automated tests.

The LLM must not invent employee skills, availability or task estimates. Information generated by the AI must be reviewed, and all important capacity and assignment checks must be performed independently by the application.

## 7. Dataset and Development Environment

### 7.1 Dataset

The project will use a synthetic dataset representing a fictional organization.

The dataset will contain:

- Employee IDs and names.
- Employee skills and skill levels.
- Working hours and availability.
- Existing employee commitments.
- Project names and priorities.
- Task descriptions and estimated effort.
- Required skills for each task.
- Project deadlines.
- Task dependencies.

The synthetic data will be created and documented by the team. It will include different staffing situations, including normal workloads, limited employee availability, competing deadlines and cases where a valid allocation is not possible.

No external labelled staffing dataset is required because the project will evaluate the system using controlled scenarios with known constraints and expected outcomes.

### 7.2 Optimization Environment

Google OR-Tools will be used to develop the constraint-based optimization component.

OR-Tools documentation:
https://developers.google.com/optimization/cp

OR-Tools will be responsible for checking the staffing constraints and generating feasible assignments. It will run locally using CPU resources.

### 7.3 Proposed Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Programming language | Python | Main application development |
| User interface | Streamlit | Interactive application and dashboard |
| Data processing | Pandas | Data handling and calculations |
| Database | SQLite | Storing employees, projects and plans |
| Optimization | Google OR-Tools | Constraint-based task allocation |
| Visualization | Plotly | Charts, workload views and timelines |
| AI integration | LLM API | Interpreting natural-language requests |
| Version control | Git and GitHub | Collaboration and project tracking |
| Development environment | Visual Studio Code | Writing and testing the application |

The team will review the licenses and usage conditions of the selected libraries and services before including them in the final application. API keys will be stored securely and will not be committed to GitHub.

## 8. Proposed System Architecture

The system will be divided into several connected components.

### 8.1 User Interface

The Streamlit interface will allow managers to enter information, manage projects, view employee workloads and review staffing plans.

### 8.2 Data Management

The database component will store employee details, skills, availability, project information, task requirements and staffing plan versions.

### 8.3 AI Requirement Interpretation

The AI component will interpret natural-language requests and convert them into structured requirements.

The manager will be able to review the extracted requirements before they are used by the optimization component.

### 8.4 Optimization Engine

The optimization engine will use Google OR-Tools to generate assignments based on employee skills, capacity, task requirements, dependencies and project priorities.

### 8.5 Validation and Conflict Detection

The validation component will independently check the generated assignments. It will identify workload violations, missing skills, deadline problems and other constraint conflicts.

Manual changes will also be checked before a plan can be approved.

### 8.6 Reporting and Visualization

The reporting component will display schedules, employee workloads, allocation results and explanations. It will also support comparisons between different plan versions.

### 8.7 Architecture Diagram

The following diagram shows the planned flow of information through the application.

```mermaid
flowchart TD
    A[Manager / Employee] --> B[Streamlit User Interface]
    B --> C[Data Management - SQLite]
    B --> D[AI Requirement Interpretation]
    D --> E[Structured Requirements]
    E --> F[Optimization Engine - OR-Tools]
    C --> F
    F --> G[Independent Constraint Validation]
    G --> H[Allocation Results]
    H --> I[Dashboard and Visualizations]
    H --> J[Plan Review and Approval]
    J --> K[Saved Plan Versions and Export]
    K --> B
```

## 9. Allocation Constraints and Optimization Approach

The optimization component will distinguish between hard constraints and soft constraints.

### 9.1 Hard Constraints

Hard constraints are rules that must always be respected.

Examples include:

- An employee cannot be assigned more work than their available capacity.
- An employee must have the required skills for an assigned task.
- An employee cannot be assigned during unavailable periods.
- Task dependencies must be respected.
- Assignments must satisfy the defined scheduling and deadline rules.

If a hard constraint cannot be satisfied, the application must report the problem rather than present an invalid allocation as a valid plan.

### 9.2 Soft Constraints

Soft constraints represent preferences that the system should try to satisfy.

Examples include:

- Giving higher-priority projects more attention.
- Distributing work more evenly across employees.
- Avoiding unnecessary changes to an already approved plan.
- Matching employees to tasks where they have stronger skills.
- Reducing scheduling disruption when a plan is revised.

Managers will be able to review the priorities used when generating a plan.

### 9.3 Optimization Objective

The system will aim to produce a staffing plan that balances project priorities, employee workload and task requirements.

The final objective weights and scoring method will be documented so that the results can be reproduced and evaluated.

## 10. Baseline and Proposed Improvement

A simple greedy assignment method will be developed as the baseline for comparison.

The baseline will assign suitable employees to tasks using a straightforward allocation order while checking basic skill and capacity requirements.

The proposed optimization approach will use Google OR-Tools to consider multiple constraints together and improve the quality of the staffing plan.

The two approaches will be compared using the same synthetic scenarios.

The evaluation will consider:

- Number of capacity violations.
- Number of skill mismatches.
- Number of deadline violations.
- Unassigned or unmet work.
- Workload distribution and fairness.
- Time required to generate a plan.
- Quality and stability of revised plans.

An optional LLM-assisted requirement-entry workflow will also be evaluated to understand whether natural-language input makes the planning process easier and more accurate.

## 11. Evaluation Plan

The application will be evaluated using reproducible synthetic data and predefined test cases.

### 11.1 Scenario Testing

At least 30 synthetic multi-project scenarios will be created. These will include both feasible and infeasible staffing situations.

The scenarios will cover different employee capacities, skill requirements, project priorities, deadlines and task dependencies.

### 11.2 Baseline Comparison

The greedy assignment approach and the OR-Tools optimization approach will be compared using the same input scenarios.

The comparison will focus on constraint violations, workload fairness, unmet work and allocation quality.

### 11.3 Mid-Project Replanning

At least 15 replanning situations will be tested.

Examples will include employee absences, urgent tasks, changed task estimates and revised project deadlines.

The team will measure how the revised plans differ from the original plans, how much work remains uncovered and how long the replanning process takes.

### 11.4 End-to-End User Journeys

The following five user journeys will be defined and tested:

**Journey 1: Employee and Project Setup**

A manager adds employees, records their skills and availability, creates projects and imports task information.

Expected result: The information is validated and stored correctly.

**Journey 2: Initial Staffing Plan**

A manager requests an allocation for several projects. The application generates a staffing plan using the available employees and project requirements.

Expected result: The generated plan satisfies all hard constraints.

**Journey 3: Plan Review and Approval**

A manager reviews the suggested assignments, checks employee workloads and approves the plan.

Expected result: The approved plan is saved and its version history is retained.

**Journey 4: What-If Replanning**

A manager makes an employee unavailable or adds an urgent task and requests a revised plan.

Expected result: The application generates a revised allocation and clearly highlights the differences from the previous plan.

**Journey 5: Infeasible Deadline and Recovery**

A manager enters a deadline that cannot be achieved with the available employees and working hours.

Expected result: The application identifies the problem, explains why the allocation is infeasible and provides possible alternatives rather than displaying an invalid schedule.

### 11.5 Usability Testing

Where practical, at least three people outside the project team will review the application.

They will be asked to complete selected tasks and provide feedback about the interface, navigation and clarity of the allocation results.

The team will record the difficulties reported and make at least one improvement based on the feedback, or document why a suggested change is not appropriate.

### 11.6 Success Criteria

The project will be considered successful when:

- The application can manage employees, projects, tasks and skills.
- Natural-language requests can be converted into reviewable structured requirements.
- The optimization engine generates allocations that pass independent hard-constraint validation.
- The application identifies infeasible staffing situations and explains the main conflicts.
- Workload charts and project timelines display the allocation results clearly.
- What-if scenarios can be tested and compared with saved plans.
- The 30 synthetic scenarios and 15 replanning situations can be reproduced.
- The five end-to-end user journeys can be demonstrated and tested.
- The application can save approved plans and export staffing information.

All evaluation results, including unsuccessful cases and limitations, will be documented.

## 12. Project Milestones

The project will be developed in stages to make sure that the main components work before they are combined into the complete application.

| Milestone | Main activities | Expected result |
|---|---|---|
| Initial setup | Create GitHub repository, proposal, project structure and synthetic data plan | Project foundation |
| v0.1 – Feasibility and baseline | Prepare sample data, implement basic allocation and test initial constraints | Working baseline |
| Core development | Develop database, AI requirement entry and optimization components | Main components ready |
| v0.2 – Integrated workflow | Connect the interface, database, AI and solver | End-to-end workflow |
| Testing and evaluation | Run scenario tests, replanning tests and usability review | Evaluation results |
| v1.0 – Final product | Fix issues, complete documentation and prepare the demonstration | Tested final application |

The team will review progress regularly and update the project plan when necessary.

## 13. Team Responsibilities

The project will be developed by three team members. Each member will have a main area of responsibility, while all members will contribute to integration, testing and documentation.

### 13.1 Kuna Sharma – Data and Database Management

Main responsibilities:

- Create the synthetic employee, project and task datasets.
- Define employee skills, availability and capacity information.
- Design and manage the SQLite database.
- Implement employee and project data management.
- Develop CSV import and data validation features.
- Support testing of the stored data and database operations.

### 13.2 Rohan Ramashray Kushwaha – AI and Optimization

Main responsibilities:

- Develop the task and employee skill-matching logic.
- Implement workload and capacity calculations.
- Build the Google OR-Tools optimization model.
- Define hard and soft constraints.
- Develop conflict detection and infeasibility checks.
- Implement what-if replanning and compare allocation results.
- Support evaluation of the optimization approach.

### 13.3 Bimal Tenson – Frontend and AI Integration

Main responsibilities:

- Develop the Streamlit user interface.
- Build the main dashboard and project workspace.
- Integrate the interface with the database and optimization engine.
- Implement natural-language staffing request entry using an LLM API.
- Display allocation recommendations and validation results.
- Develop workload charts, heatmaps and project timeline views.
- Support plan review, approval and export features.

### 13.4 Shared Responsibilities

All three team members will contribute to:

- Project planning and requirement discussions.
- System architecture and integration.
- Testing and debugging.
- Evaluation of the application.
- GitHub issues, commits and documentation.
- Final report and presentation.

Each member should understand the overall system, not only their assigned component.

## 14. Risks and Mitigation

| Potential risk | Possible impact | Mitigation |
|---|---|---|
| Incorrect or incomplete input data | Invalid staffing recommendations | Add input validation and clear error messages |
| Complex optimization constraints | Longer development time | Start with basic constraints and extend gradually |
| No feasible staffing solution | Projects may remain understaffed | Explain conflicts and suggest realistic alternatives |
| LLM produces incorrect requirements | Wrong planning preferences | Require manager review before optimization |
| Integration difficulties | Components may not work together | Define interfaces early and integrate regularly |
| API cost or service limitations | AI features may become unavailable | Limit API usage and provide a clear fallback |
| Uneven team contributions | Delays and knowledge gaps | Track tasks and contributions through GitHub |
| Unexpected application errors | Interrupted user workflow | Add automated tests and recoverable error handling |

## 15. GitHub and Development Management

GitHub will be used throughout the project to manage the source code, track progress and coordinate the work of all team members.

The repository will contain:

- `README.md` – Project introduction and setup instructions.
- `docs/proposal.md` – Complete project proposal.
- `app.py` – Main Streamlit application.
- Source code for data management, optimization and AI integration.
- `tests/` – Automated tests.
- `data/` – Documented synthetic sample data.
- `PROGRESS.md` – Weekly project progress updates.
- Architecture diagrams and evaluation documentation.

The team will use meaningful commits and GitHub issues or pull requests to record development activities.

The project will maintain the following release milestones:

- **v0.1:** Feasibility and baseline implementation.
- **v0.2:** Integrated end-to-end application workflow.
- **v1.0:** Tested final product with evaluation evidence and documentation.

API keys, passwords and private information will never be committed to the repository.

## 16. Expected Outcome

At the end of the project, the team expects to deliver a working ResourcePlanner application that helps managers organize employees and allocate work across multiple projects.

Users will be able to manage employee skills and availability, create projects and tasks, enter staffing preferences, generate optimized allocations and review the results through an interactive dashboard.

The application will also support what-if planning, explain staffing conflicts and allow managers to save and export approved plans.

The final product will be evaluated using synthetic scenarios, baseline comparisons, replanning tests and user feedback. The team will document the results, limitations and possible improvements for future development.

## 17. Conclusion

ResourcePlanner aims to make project staffing more organized, transparent and manageable. By combining natural-language AI assistance with a formal optimization solver, the system will help managers make staffing decisions based on actual employee skills, availability and project requirements.

The project will focus not only on generating assignments but also on checking whether those assignments are realistic and explaining problems when they cannot be achieved.

Through the development and evaluation of this application, the team aims to demonstrate how AI and optimization techniques can work together to solve a practical project management problem.