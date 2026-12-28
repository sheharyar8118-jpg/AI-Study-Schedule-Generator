# StudySmart — Classroom Demo Guide

This project currently runs on your own computer. It is not a hosted public website, so the demo URL is local: http://127.0.0.1:5000

## Before the presentation
1. Install Python 3.10 or newer.
2. Open the project folder in File Explorer.
3. Double-click `run_demo.bat` (or follow the manual commands in README.md).
4. Wait until the terminal says the Flask development server is running.
5. Open http://127.0.0.1:5000 in Chrome or Edge.

## Live demonstration (about 3 minutes)
1. **Sign up:** create a demonstration account with a fictional name and email.
2. **Log in:** enter the same demo credentials.
3. **Add task 1:** Subject = Machine Learning; Task = Prepare lecture 3; Deadline = choose a date 2 days from today; Hours = 2; Difficulty = 4.
4. **Add task 2:** Subject = Operating Systems; Task = Revise process management; Deadline = choose a date 5 days from today; Hours = 3; Difficulty = 3.
5. **Set availability:** choose 3 hours per day, start time 16:00, end time 20:00; save it.
6. **Generate schedule:** click Generate weekly schedule. Explain that the app sorts tasks using deadline urgency, difficulty, and estimated effort, then fits them into available study time.
7. **Complete a task:** mark one task complete and generate the plan again. Explain that completed tasks are excluded.
8. **Export:** click Export CSV to download the schedule.

## What to say to the teacher
“StudySmart is a web-based study planner made with Python Flask and SQLite. A student can create an account, add assignments, set daily available study hours, and generate a seven-day study plan. The planner uses a clear rule-based priority score based on deadline, difficulty, and estimated effort. It also allows the student to export the plan as a CSV file. This version uses a rule-based scheduling algorithm; it is not a trained machine-learning model.”

## Important presentation notes
- Use fictional demo details only; do not enter your personal password or private information.
- Keep the terminal window open while demonstrating. Closing it stops the local website.
- If the page does not open, check that the terminal still shows the Flask server running.
- The project is not publicly hosted. A teacher can inspect the source code on GitHub, but to interact with the app they need to run it locally unless you deploy it to a hosting service.
