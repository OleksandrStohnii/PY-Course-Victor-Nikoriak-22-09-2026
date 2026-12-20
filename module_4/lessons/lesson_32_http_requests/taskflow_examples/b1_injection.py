# Block 1 — injection.py: a value from outside breaks a hand-built URL
import os
import requests

BASE = "http://127.0.0.1:8029"
HEADERS = {"Authorization": f"Bearer {os.environ['TASKFLOW_TOKEN']}"}

chosen_status = "todo&assignee_id=2"

hand_built = requests.get(
    f"{BASE}/projects/1/tasks?status={chosen_status}", headers=HEADERS, timeout=5
)
print("hand-built:", hand_built.status_code, hand_built.json()["count"], "tasks")

with_params = requests.get(
    f"{BASE}/projects/1/tasks", params={"status": chosen_status},
    headers=HEADERS, timeout=5
)
print("params    :", with_params.status_code, with_params.json()["error"]["details"])
