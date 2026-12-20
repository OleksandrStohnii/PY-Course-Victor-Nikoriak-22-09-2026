# Block 1 — statuses.py: requests does not raise on 4xx/5xx until you ask
import os
import requests

BASE = "http://127.0.0.1:8029"
HEADERS = {"Authorization": f"Bearer {os.environ['TASKFLOW_TOKEN']}"}

response = requests.get(f"{BASE}/tasks/9999", headers=HEADERS, timeout=5)
print(response.status_code, response.ok)
response.raise_for_status()
