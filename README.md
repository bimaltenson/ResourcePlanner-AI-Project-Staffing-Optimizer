# ResourcePlanner – AI Project Staffing Optimizer

## 1. About the Project

Managing employees across multiple projects can be difficult, especially when each project has different requirements, deadlines and priorities. Project managers need to consider employee skills, availability and existing workloads before assigning new tasks.

ResourcePlanner is an AI-powered project staffing and resource allocation system that aims to make this process easier.

The application will help managers assign employees to suitable tasks, monitor workloads and identify possible scheduling problems. It will combine AI assistance with an optimization solver to generate staffing plans based on actual employee information and project requirements.

The main purpose of this project is to develop a practical application that helps managers make better staffing decisions while keeping workloads balanced and project schedules realistic.

## 2. Project Objectives

The main objectives of ResourcePlanner are:

- Make it easier to manage employees and multiple projects in one place.
- Match employees to tasks based on their skills.
- Consider employee availability and existing commitments.
- Use AI to understand staffing requests written in natural language.
- Generate suitable task assignments using an optimization solver.
- Identify workload problems, skill gaps and deadline conflicts.
- Display employee workloads and project schedules through visualizations.
- Allow managers to test changes before approving a revised staffing plan.

## 3. Planned Features

The application is expected to include the following features:

### Employee Management
- Add and manage employee information.
- Record employee skills and skill levels.
- Track working hours and availability.
- Monitor existing commitments and workloads.

### Project and Task Management
- Create and manage multiple projects.
- Add tasks with estimated working hours.
- Define required skills for each task.
- Set project priorities and deadlines.
- Manage dependencies between tasks. 

### AI-Assisted Staffing Requests
- Allow managers to describe staffing requirements in everyday language.
- Convert requests into structured requirements.
- Let managers review the extracted requirements before planning.

### Automatic Task Allocation
- Match employees with suitable tasks.
- Consider employee skills and available working hours.
- Use Google OR-Tools to generate allocations.
- Check whether assignments satisfy the defined constraints.

### Workload Dashboard
- Display employee workload charts.
- Show project timelines.
- Identify overloaded employees.
- Highlight scheduling and capacity problems.

### What-If Planning
- Test employee absences.
- Add urgent tasks.
- Change task effort estimates.
- Modify project deadlines.
- Compare revised plans with existing plans.

### Plan Approval and Export
- Review suggested employee assignments.
- Save draft and approved plans.
- Maintain plan versions.
- Export staffing schedules and allocation information.

## 4. Technologies Used

The following technologies are planned for the project:

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Building the web application |
| Pandas | Data processing and management |
| Plotly | Interactive charts and visualizations |
| SQLite | Storing application data |
| Google OR-Tools | Task allocation and optimization |
| LLM API | Understanding natural-language staffing requests |
| Git | Version control |
| GitHub | Team collaboration and project management |
| Visual Studio Code | Development environment |

## 5. System Overview

ResourcePlanner will contain several connected components:

1. **User Interface:** Allows managers to enter information, manage projects and view staffing results.
2. **Database:** Stores employee details, skills, availability, projects, tasks and staffing plans.
3. **AI Component:** Interprets natural-language requests and converts them into structured requirements.
4. **Optimization Engine:** Uses Google OR-Tools to generate suitable employee assignments.
5. **Validation Component:** Checks workload, skills, availability and scheduling constraints.
6. **Dashboard:** Displays project timelines, workload charts and allocation results.

The AI component will assist with understanding manager preferences. The optimization solver and validation component will be responsible for checking whether assignments are feasible.

## 6. Project Structure

The planned project structure is:

```text
ResourcePlanner/
│
├── docs/
│   └── proposal.md
│
├── data/
│   └── synthetic_data.csv
│
├── src/
│   ├── database/
│   ├── optimization/
│   ├── ai/
│   └── visualization/
│
├── tests/
│
├── .gitignore
├── app.py
├── README.md
├── requirements.txt
└── PROGRESS.md
```

The structure will be expanded as development continues.

## 7. Installation and Setup

Follow these steps to run the application locally.

### Prerequisites

- Python 3.13
- Git
- Visual Studio Code

### Step 1: Clone the Repository

```bash
git clone https://github.com/bimaltenson/ResourcePlanner-AI-Project-Staffing-Optimizer.git
```

### Step 2: Open the Project Folder

```bash
cd ResourcePlanner-AI-Project-Staffing-Optimizer
```

### Step 3: Create a Virtual Environment

```bash
python -m venv .venv
```

### Step 4: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 5: Install the Current Application Dependencies

```bash
python -m pip install streamlit pandas plotly
```

Additional packages, including Google OR-Tools and any selected LLM integration dependencies, will be added as their components are developed.

### Step 6: Run the Application

```bash
python -m streamlit run app.py
```

The application will open in your web browser.

## 8. Dataset

The project will use a synthetic dataset representing a fictional organization.

It will contain information about:

- Employees and their skills.
- Employee working hours and availability.
- Existing employee commitments.
- Projects and their priorities.
- Tasks and estimated effort.
- Required skills for tasks.
- Project deadlines and task dependencies.

The team will create and document the synthetic data. It will include both feasible and infeasible staffing situations for testing and evaluation.

No external labelled staffing dataset is required.

## 9. Testing and Evaluation

The application will be evaluated using different synthetic project scenarios.

The planned evaluation includes:

- At least 30 synthetic multi-project scenarios.
- At least 15 mid-project replanning situations.
- Comparison between a simple greedy allocation method and the OR-Tools optimization approach.
- Testing of employee capacity and skill constraints.
- Testing of deadline conflicts and infeasible assignments.
- Evaluation of workload distribution and fairness.
- Five end-to-end user journeys.
- Usability feedback from at least three people outside the team, where practical.

The team will document the results, including unsuccessful cases and limitations.

## 10. Team Members and Responsibilities

The project is being developed by three team members.

### Kuna Sharma – Data and Database Management

- Prepare synthetic employee and project datasets.
- Manage employee skills and availability information.
- Design and maintain the SQLite database.
- Implement employee and project data management.
- Develop CSV import and data validation features.

### Rohan Ramashray Kushwaha – AI and Optimization

- Develop employee skill-matching logic.
- Implement workload and capacity calculations.
- Build the Google OR-Tools optimization model.
- Define hard and soft constraints.
- Develop conflict detection and what-if replanning.

### Bimal Tenson – Frontend and AI Integration

- Develop the Streamlit user interface.
- Build the main dashboard and project workspace.
- Integrate the interface with the database and optimization engine.
- Implement natural-language staffing requests using an LLM API.
- Display allocation results and recommendations.
- Develop workload charts, heatmaps and project timelines.
- Support plan review, approval and export features.

All team members will contribute to integration, testing, documentation and the final presentation.

## 11. Development Milestones

The project will be developed in stages.

| Version | Planned work |
|---|---|
| v0.1 | Initial setup, synthetic data and basic allocation baseline |
| v0.2 | Integration of the database, AI, optimization and user interface |
| v1.0 | Tested application, evaluation results and final documentation |

The team will use GitHub to track development activities and maintain regular progress updates.

## 12. Project Status

**Current stage: Initial Setup**

Completed:
- Created the GitHub repository.
- Prepared the initial project proposal.
- Set up the local Python environment.
- Created the initial Streamlit dashboard.
- Added the `.gitignore` file.
- Created the first Git commit and pushed it to GitHub.

Planned:
- Develop the database and synthetic dataset.
- Implement employee and project management.
- Build the optimization engine.
- Integrate AI-assisted requirement entry.
- Develop the complete dashboard.
- Perform testing and evaluation.

This section will be updated as the project develops.

## 13. Repository

GitHub repository:

https://github.com/bimaltenson/ResourcePlanner-AI-Project-Staffing-Optimizer

## 14. Future Improvements

Possible future improvements include:

- More advanced workload balancing.
- Additional optimization objectives.
- Improved staffing recommendations.
- Better reporting and export options.
- Additional what-if planning scenarios.
- Improved user experience based on feedback.

## 15. Conclusion

ResourcePlanner aims to make project staffing more organized and manageable. By combining AI assistance with optimization techniques, the application will help managers assign employees based on their skills, availability and project requirements.

The team will develop the application step by step, test it using realistic synthetic scenarios and evaluate whether it can produce reliable and useful staffing plans.
