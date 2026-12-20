# Block 1 — tasks.py: filters through params, never glued into the URL
import os
import requests

BASE = "http://127.0.0.1:8029"
HEADERS = {"Authorization": f"Bearer {os.environ['TASKFLOW_TOKEN']}"}

response = requests.get(
    f"{BASE}/projects/1/tasks",
    params={"status": "todo", "page": 1},
    headers=HEADERS,
    timeout=5,
)
print(response.url)
payload = response.json()
print(payload["count"], "tasks")
for task in payload["results"][:3]:
    print(task["id"], task["status"], task["title"])
