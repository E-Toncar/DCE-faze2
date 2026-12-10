import calendar
import os
from datetime import date

import requests
from flask import Flask, redirect, render_template, request

BACKEND_URL = os.environ.get("BACKEND_URL", "http://backend:5000")

PRIORITIES = {1: "vysoká", 2: "střední", 3: "nízká"}
MONTHS = ["leden", "únor", "březen", "duben", "květen", "červen",
          "červenec", "srpen", "září", "říjen", "listopad", "prosinec"]

app = Flask(__name__)


@app.template_filter("cz_date")
def cz_date(iso_date):
    d = date.fromisoformat(iso_date)
    return f"{d.day}. {d.month}. {d.year}"


@app.route("/")
def index():
    tasks = requests.get(f"{BACKEND_URL}/tasks/important").json()
    return render_template(
        "index.html",
        tasks=tasks,
        priorities=PRIORITIES,
        today=date.today().isoformat(),
    )


@app.route("/calendar")
def calendar_view():
    today = date.today()
    year = request.args.get("year", today.year, type=int)
    month = request.args.get("month", today.month, type=int)

    tasks_by_day = {}
    for task in requests.get(f"{BACKEND_URL}/tasks").json():
        due = date.fromisoformat(task["due_date"])
        if due.year == year and due.month == month:
            tasks_by_day.setdefault(due.day, []).append(task)

    prev_year, prev_month = (year - 1, 12) if month == 1 else (year, month - 1)
    next_year, next_month = (year + 1, 1) if month == 12 else (year, month + 1)

    return render_template(
        "calendar.html",
        weeks=calendar.monthcalendar(year, month),
        tasks_by_day=tasks_by_day,
        month_name=MONTHS[month - 1],
        year=year,
        today_day=today.day if (today.year, today.month) == (year, month) else None,
        prev={"year": prev_year, "month": prev_month},
        next={"year": next_year, "month": next_month},
    )


@app.route("/add", methods=["POST"])
def add_task():
    requests.post(f"{BACKEND_URL}/tasks", json={
        "title": request.form["title"],
        "due_date": request.form["due_date"],
        "priority": request.form["priority"],
    })
    return redirect("/")


@app.route("/done/<int:id>", methods=["POST"])
def mark_done(id):
    requests.post(f"{BACKEND_URL}/tasks/{id}/done")
    return redirect(request.referrer or "/")


@app.route("/delete/<int:id>", methods=["POST"])
def delete_task(id):
    requests.delete(f"{BACKEND_URL}/tasks/{id}")
    return redirect(request.referrer or "/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
