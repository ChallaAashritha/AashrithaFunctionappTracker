import json
import os
from datetime import date
import azure.functions as func

LOG_FILE = os.path.join(os.path.dirname(__file__), "../employee_logs.json")


def main(req: func.HttpRequest) -> func.HttpResponse:
    try:
        body = req.get_json()
    except ValueError:
        return func.HttpResponse("Invalid JSON body.", status_code=400)

    employee_name  = body.get("employeeName", "").strip()
    employee_id    = body.get("employeeId")
    task_completed = body.get("taskCompleted", "").strip()
    hours_worked   = body.get("hoursWorked")

    if not employee_name or not employee_id or not task_completed or hours_worked is None:
        return func.HttpResponse("All fields are required.", status_code=400)

    try:
        employee_id = int(employee_id)
    except (ValueError, TypeError):
        return func.HttpResponse("Employee ID must be a valid integer.", status_code=400)

    try:
        hours = float(hours_worked)
        if hours < 0:
            raise ValueError
    except (ValueError, TypeError):
        return func.HttpResponse("Hours Worked must be a valid non-negative number.", status_code=400)

    with open(LOG_FILE, "r") as f:
        logs = json.load(f)

    today = date.today().isoformat()

    today_hours = sum(
        l["hoursWorked"]
        for l in logs
        if str(l["employeeId"]) == str(employee_id) and l["date"] == today
    )

    if today_hours + hours > 8:
        return func.HttpResponse(
            f"Employee already logged {today_hours}h today. Cannot exceed 8 hours.",
            status_code=400
        )

    logs.append({
        "employeeName":  employee_name,
        "employeeId":    employee_id,
        "taskCompleted": task_completed,
        "hoursWorked":   hours,
        "date":          today
    })

    with open(LOG_FILE, "w") as f:
        json.dump(logs, f, indent=2)

    return func.HttpResponse(f"Work log saved for {employee_name}!", status_code=200)
