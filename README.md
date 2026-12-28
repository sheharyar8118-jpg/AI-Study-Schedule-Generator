# StudySmart – AI-Based Study Schedule Generator

## Project overview
StudySmart is a beginner-friendly web application that helps university students organize assignments and revision tasks. Students enter subjects, task names, deadlines, estimated study hours, difficulty, and their available study time. The app creates a seven-day study plan.

> **Important:** The current scheduler is a transparent rule-based algorithm, not a trained machine-learning model. It is described honestly as an AI-themed study-planning project; it does not claim to learn from student data.

## Features
- Student registration, login, and logout.
- Passwords stored as secure hashes, not plain text.
- Personal dashboard with task counts.
- Add tasks, mark them complete, and delete them.
- Set daily study-hour limits and preferred start/end times.
- Prioritize pending tasks using deadline urgency, difficulty, and estimated effort.
- Generate a seven-day plan with suggested start and end times.
- Show tasks that do not fit as **Not scheduled**.
- Export the generated plan to CSV.
- SQLite database with user-specific task records.

## Technology used
- Python 3
- Flask
- SQLite
- Werkzeug password hashing
- HTML and CSS
- CSV export
- Python unittest

## Project structure
```
AI-Study-Schedule-Generator/
├── app.py
├── requirements.txt
├── README.md
├── data/
│   └── sample_tasks.csv
├── static/
│   └── style.css
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── login.html
│   └── signup.html
└── tests/
    ├── test_algorithm.py
    └── test_cases.md
```

## How the priority score works
Each pending task receives a score made from three parts:

1. **Urgency:** overdue or due today = 10; due within 2 days = 8; within 5 days = 6; within 10 days = 3; later = 1.
2. **Difficulty:** difficulty rating multiplied by 2.
3. **Effort:** estimated hours, capped at 5 points.

Tasks with higher scores are placed first. The schedule respects both the daily hour limit and the preferred time window.

## Installation on Windows
Install Python 3.10 or newer first. Then open PowerShell in the project folder and run:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py app.py
```

If PowerShell blocks environment activation, use Command Prompt instead:

```bat
py -m venv .venv
.venv\Scripts\activate.bat
py -m pip install -r requirements.txt
py app.py
```

Open **http://127.0.0.1:5000** in your browser and create an account.

## Run tests
With the virtual environment activated and dependencies installed:

```powershell
py -m unittest discover -s tests -v
```

Manual test scenarios are documented in `tests/test_cases.md`.

## Sample data
`data/sample_tasks.csv` contains fictional demonstration tasks only. It is not a real student dataset and is not used to train a machine-learning model. Each user’s own tasks are stored locally in SQLite.

## Limitations and future work
- The current priority method is rule-based rather than a trained ML model.
- Study blocks are scheduled in hour-based chunks.
- Email reminders, password reset, and calendar integration are not included.
- Future versions could add a learned recommendation model after collecting an appropriate, consent-based dataset.

## Security notes
- Do not commit the local SQLite database, passwords, or a `.env` file.
- The fallback Flask secret key is for local classroom demonstration only. For deployment, set a long random `SECRET_KEY` environment variable and disable debug mode.
- This development server is intended for local testing, not public production hosting.

## GitHub submission
Submit this repository URL to your LMS if it matches your instructor’s instructions:
https://github.com/sheharyar8118-jpg/AI-Study-Schedule-Generator

If a collaborator invitation is required, invite only the exact email address supplied by your instructor through **Settings → Collaborators**.
