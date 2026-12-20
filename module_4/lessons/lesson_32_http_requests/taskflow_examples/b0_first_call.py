# Block 0 — first_call.py: the same request as `curl -i`, from Python
import os
import requests

BASE = "http://127.0.0.1:8029"
TOKEN = os.environ["TASKFLOW_TOKEN"]

response = requests.get(
    f"{BASE}/projects",
    headers={"Authorization": f"Bearer {TOKEN}"},
    timeout=5,
)

print(response.status_code, response.reason)
print(response.headers["Content-Type"])
print(response.request.method, response.request.url)
print(len(response.json()), "projects")
print(response.json()[0])
