import json
import os
import logging
from datetime import date
import azure.functions as func

LOG_FILE = os.path.join(os.path.dirname(__file__), "../employee_logs.json")


def main(myTimer: func.TimerRequest) -> None:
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

    employees   = list(emp_map.values())
    total_hours = sum(e["hours"] for e in employees)
    avg_hours   = round(total_hours / len(employees), 2) if employees else 0
    under_four  = [e["name"] for e in employees if e["hours"] < 4]

    logging.info(f"[TimerSummary] Date: {today}")
    logging.info(f"[TimerSummary] Total Employees: {len(employees)}")
    logging.info(f"[TimerSummary] Total Hours: {total_hours}")
    logging.info(f"[TimerSummary] Average Hours: {avg_hours}")
    logging.info(f"[TimerSummary] Under 4 hrs: {', '.join(under_four) if under_four else 'None'}")
