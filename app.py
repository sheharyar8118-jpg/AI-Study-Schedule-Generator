from flask import Flask, render_template, request, redirect, url_for, session, flash, make_response
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os
import csv
from io import StringIO
from datetime import date, datetime, timedelta
from functools import wraps

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "study_planner.db")
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-development-secret")


def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL, subject TEXT NOT NULL,
            title TEXT NOT NULL, due_date TEXT NOT NULL,
            duration REAL NOT NULL, difficulty INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending',
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE)""")
        con.execute("""CREATE TABLE IF NOT EXISTS availability (
            user_id INTEGER PRIMARY KEY, hours_per_day REAL NOT NULL,
            start_time TEXT NOT NULL, end_time TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE)""")


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper


def priority_score(task, today=None):
    """Transparent score based on deadline urgency, difficulty, and effort."""
    today = today or date.today()
    due = date.fromisoformat(task["due_date"])
    days_left = (due - today).days
    urgency = (10 if days_left <= 0 else 8 if days_left <= 2 else
               6 if days_left <= 5 else 3 if days_left <= 10 else 1)
    difficulty = int(task["difficulty"]) * 2
    effort = min(float(task["duration"]), 5)
    return urgency + difficulty + effort


def generate_schedule(tasks, hours_per_day, start_time="16:00", end_time="20:00", days=7):
    """Place highest-priority pending tasks into the student's daily time window."""
    start = datetime.strptime(start_time, "%H:%M")
    end = datetime.strptime(end_time, "%H:%M")
    window_hours = (end - start).total_seconds() / 3600
    capacity = min(float(hours_per_day), window_hours)
    pending = [dict(task) for task in tasks if task["status"] != "Completed"]
    pending.sort(key=lambda task: priority_score(task), reverse=True)

    schedule = []
    dates = [(date.today() + timedelta(days=i)).isoformat() for i in range(days)]
    remaining = {day: capacity for day in dates}
    used = {day: 0.0 for day in dates}

    for task in pending:
        hours_left = float(task["duration"])
        for day in dates:
            if hours_left <= 0:
                break
            block = min(hours_left, remaining[day])
            if block <= 0:
                continue
            slot_start = start + timedelta(hours=used[day])
            slot_end = slot_start + timedelta(hours=block)
            schedule.append({
                "day": day, "subject": task["subject"], "title": task["title"],
                "hours": round(block, 2),
                "start_time": slot_start.strftime("%H:%M"),
                "end_time": slot_end.strftime("%H:%M"),
                "priority": round(priority_score(task), 1),
                "reason": "Earlier deadline, higher difficulty, and/or longer estimated effort."
            })
            remaining[day] -= block
            used[day] += block
            hours_left -= block
        if hours_left > 0:
            schedule.append({
                "day": "Not scheduled", "subject": task["subject"], "title": task["title"],
                "hours": round(hours_left, 2), "start_time": "—", "end_time": "—",
                "priority": round(priority_score(task), 1),
                "reason": "Not enough available study time this week. Increase daily hours or reduce workload."
            })
    return schedule


@app.route("/")
def index():
    return redirect(url_for("dashboard") if "user_id" in session else url_for("login"))


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash("Enter your name, a valid email, and a password of at least 8 characters.", "error")
        else:
            try:
                with db() as con:
                    cur = con.execute(
                        "INSERT INTO users(name,email,password_hash) VALUES(?,?,?)",
                        (name, email, generate_password_hash(password)))
                    con.execute(
                        "INSERT INTO availability(user_id,hours_per_day,start_time,end_time) VALUES(?,?,?,?)",
                        (cur.lastrowid, 3, "16:00", "20:00"))
                flash("Account created. Please log in.", "success")
                return redirect(url_for("login"))
            except sqlite3.IntegrityError:
                flash("That email is already registered.", "error")
    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        with db() as con:
            user = con.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            return redirect(url_for("dashboard"))
        flash("Incorrect email or password.", "error")
    return render_template("login.html")


@app.route("/logout", methods=["GET", "POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    with db() as con:
        tasks = con.execute(
            "SELECT * FROM tasks WHERE user_id=? ORDER BY due_date",
            (session["user_id"],)).fetchall()
        availability = con.execute(
            "SELECT * FROM availability WHERE user_id=?",
            (session["user_id"],)).fetchone()
    completed = sum(1 for task in tasks if task["status"] == "Completed")
    schedule = session.pop("latest_schedule", None)
    return render_template("dashboard.html", tasks=tasks, availability=availability,
                           completed=completed, total=len(tasks), schedule=schedule,
                           today=date.today().isoformat())


@app.route("/task/add", methods=["POST"])
@login_required
def add_task():
    subject = request.form.get("subject", "").strip()
    title = request.form.get("title", "").strip()
    due = request.form.get("due_date", "")
    try:
        duration = float(request.form.get("duration", ""))
        difficulty = int(request.form.get("difficulty", ""))
        if not subject or not title or not due or duration <= 0 or difficulty not in range(1, 6):
            raise ValueError()
        date.fromisoformat(due)
        with db() as con:
            con.execute("""INSERT INTO tasks(user_id,subject,title,due_date,duration,difficulty)
                           VALUES(?,?,?,?,?,?)""",
                        (session["user_id"], subject, title, due, duration, difficulty))
        flash("Task added successfully.", "success")
    except (ValueError, TypeError):
        flash("Please enter valid task details. Duration must be positive and difficulty 1–5.", "error")
    return redirect(url_for("dashboard"))


@app.route("/task/<int:task_id>/complete", methods=["POST"])
@login_required
def complete_task(task_id):
    with db() as con:
        con.execute("UPDATE tasks SET status='Completed' WHERE id=? AND user_id=?",
                    (task_id, session["user_id"]))
    return redirect(url_for("dashboard"))


@app.route("/task/<int:task_id>/delete", methods=["POST"])
@login_required
def delete_task(task_id):
    with db() as con:
        con.execute("DELETE FROM tasks WHERE id=? AND user_id=?",
                    (task_id, session["user_id"]))
    return redirect(url_for("dashboard"))


@app.route("/availability", methods=["POST"])
@login_required
def save_availability():
    try:
        hours = float(request.form.get("hours_per_day", ""))
        start = request.form.get("start_time", "16:00")
        end = request.form.get("end_time", "20:00")
        start_dt = datetime.strptime(start, "%H:%M")
        end_dt = datetime.strptime(end, "%H:%M")
        window_hours = (end_dt - start_dt).total_seconds() / 3600
        if not 0.5 <= hours <= 16 or window_hours <= 0 or hours > window_hours:
            raise ValueError()
        with db() as con:
            con.execute("""INSERT INTO availability(user_id,hours_per_day,start_time,end_time)
                VALUES(?,?,?,?) ON CONFLICT(user_id) DO UPDATE SET
                hours_per_day=excluded.hours_per_day,start_time=excluded.start_time,end_time=excluded.end_time""",
                (session["user_id"], hours, start, end))
        flash("Availability saved.", "success")
    except (ValueError, TypeError):
        flash("Enter daily hours from 0.5 to 16, and make sure they fit inside a valid start/end time range.", "error")
    return redirect(url_for("dashboard"))


@app.route("/generate", methods=["POST"])
@login_required
def generate():
    with db() as con:
        tasks = con.execute(
            "SELECT * FROM tasks WHERE user_id=? AND status!='Completed'",
            (session["user_id"],)).fetchall()
        availability = con.execute(
            "SELECT * FROM availability WHERE user_id=?",
            (session["user_id"],)).fetchone()
    session["latest_schedule"] = generate_schedule(
        tasks,
        availability["hours_per_day"] if availability else 3,
        availability["start_time"] if availability else "16:00",
        availability["end_time"] if availability else "20:00")
    return redirect(url_for("dashboard"))


@app.route("/export")
@login_required
def export():
    with db() as con:
        tasks = con.execute(
            "SELECT * FROM tasks WHERE user_id=? AND status!='Completed'",
            (session["user_id"],)).fetchall()
        availability = con.execute(
            "SELECT * FROM availability WHERE user_id=?",
            (session["user_id"],)).fetchone()
    schedule = generate_schedule(
        tasks,
        availability["hours_per_day"] if availability else 3,
        availability["start_time"] if availability else "16:00",
        availability["end_time"] if availability else "20:00")
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["Day", "Start Time", "End Time", "Subject", "Task", "Hours", "Priority", "Reason"])
    for item in schedule:
        writer.writerow([item["day"], item["start_time"], item["end_time"], item["subject"],
                         item["title"], item["hours"], item["priority"], item["reason"]])
    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = "attachment; filename=weekly_study_schedule.csv"
    response.headers["Content-Type"] = "text/csv; charset=utf-8"
    return response


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
