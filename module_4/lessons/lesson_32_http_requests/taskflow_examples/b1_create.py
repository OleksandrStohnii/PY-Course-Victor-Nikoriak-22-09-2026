# Block 1 — create.py: POST with json=, 201 + Location, 422 + details
import os
import requests

BASE = "http://127.0.0.1:8029"
HEADERS = {"Authorization": f"Bearer {os.environ['TASKFLOW_TOKEN']}"}

response = requests.post(
    f"{BASE}/projects/1/tasks",
    json={"title": "Write the TaskFlow client", "priority": "high"},
    headers=HEADERS,
    timeout=5,
)
print(response.status_code, response.headers["Location"])
print(response.json())

bad = requests.post(
    f"{BASE}/projects/1/tasks",
    json={"title": "", "status": "almost_done"},
    headers=HEADERS,
    timeout=5,
)
print(bad.status_code)
print(bad.json()["error"]["details"])
