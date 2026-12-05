
import json
from datetime import date
from config import TASKS_FILE


def get_tasks():
    with open(TASKS_FILE, "r") as file:
        tasks = json.load(file)

    pending_tasks = []

    for task in tasks:
        if not task["completed"]:
            due_date = date.fromisoformat(task["due"])
            days_until_due = (due_date - date.today()).days

            task["days_until_due"] = days_until_due
            pending_tasks.append(task)

    pending_tasks.sort(key=lambda task: task["due"])

    return pending_tasks

