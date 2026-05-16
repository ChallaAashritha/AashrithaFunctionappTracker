import json
import os
from datetime import date
import azure.functions as func

LOG_FILE = os.path.join(os.path.dirname(__file__), "../employee_logs.json")


def main(req: func.HttpRequest) -> func.HttpResponse:
    today = date.today().isoformat()

    with open(LOG_FILE, "r") as f:
        logs = json.load(f)

    today_logs = [l for l in logs if l["date"] == today]

    emp_map = {}
    for l in today_logs:
        eid = l["employeeId"]
        if eid not in emp_map:
            emp_map[eid] = {"name": l["employeeName"], "hours": 0}
        emp_map[eid]["hours"] += l["hoursWorked"]

    employees      = list(emp_map.values())
    total_employees = len(employees)
    total_hours    = sum(e["hours"] for e in employees)
    avg_hours      = round(total_hours / total_employees, 2) if total_employees > 0 else 0
    under_four     = [e["name"] for e in employees if e["hours"] < 4]

    result = {
        "date":            today,
        "totalEmployees":  total_employees,
        "totalHours":      total_hours,
        "avgHours":        avg_hours,
        "underFourHours":  under_four
    }

    return func.HttpResponse(
        body=json.dumps(result),
        status_code=200,
        mimetype="application/json"
    )
