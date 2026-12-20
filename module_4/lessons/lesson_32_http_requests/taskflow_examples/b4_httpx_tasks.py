# Block 4 — httpx_tasks.py: the same client on httpx, with base_url and a safe timeout
import os
import httpx

with httpx.Client(
    base_url="http://127.0.0.1:8029",
    headers={"Authorization": f"Bearer {os.environ['TASKFLOW_TOKEN']}"},
    timeout=httpx.Timeout(5.0, connect=3.0),
) as client:
    response = client.get("/projects/1/tasks", params={"status": "todo"})
    response.raise_for_status()
    print(response.status_code, response.json()["count"])

    created = client.post("/projects/1/tasks", json={"title": "From httpx"})
    print(created.status_code, created.headers["Location"])
